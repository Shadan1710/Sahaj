from __future__ import annotations

import json
import logging
import math
import os
import re
import uuid
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from typing import Any

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel, Field

from app.scheme_config import DEFAULT_INTEREST_RATE, DEFAULT_MORATORIUM_MONTHS, DEFAULT_TENURE_MONTHS, MARGIN_RATIO, AGENCY_SHARE, MICRO_FINANCE_LIMIT, TERM_LOAN_MAX
from app.services.emi import calculate_emi
from app.services.loan import classify_loan
from app.services.report import build_business_report

ROOT = Path(__file__).parent
CATEGORIES = json.loads((ROOT / 'data/categories.json').read_text())
ANALYSES: dict[str, dict[str, Any]] = {}

app = FastAPI(title='Sahaj Vyapar API', version='0.2.0')
market_logger = logging.getLogger('sahajvyapar.market')
origins = [item.strip() for item in os.getenv('ALLOWED_ORIGINS', 'http://localhost:3000').split(',') if item.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_origin_regex=r'https://.*\.manus\.computer', allow_credentials=True, allow_methods=['*'], allow_headers=['*'])

class ClassifyRequest(BaseModel):
    marginCapital: Decimal = Field(gt=0)

class FinanceRequest(BaseModel):
    principal: Decimal = Field(gt=0)
    annualRate: Decimal = Field(ge=0)
    tenureMonths: int = Field(gt=0, le=360)
    moratoriumMonths: int = Field(ge=0)
    monthlyIncome: Decimal | None = Field(default=None, gt=0)

class AnalysisRequest(BaseModel):
    state: str
    district: str
    village: str
    lat: float = 13.2443
    lng: float = 77.7114
    marginCapital: Decimal = Field(gt=0)
    categoryId: str
    language: str = 'en'

class CompareRequest(BaseModel):
    location: dict[str, Any]
    marginCapital: Decimal = Field(gt=0)
    categoryIds: list[str] = Field(min_length=2, max_length=3)
    language: str = 'en'

class MarketRequest(BaseModel):
    lat: float = Field(ge=-90, le=90)
    lng: float = Field(ge=-180, le=180)
    category: str = ''
    radiusKm: float = Field(default=3, ge=1, le=5)

class LocationSearchRequest(BaseModel):
    query: str = Field(min_length=2, max_length=160)

class ReverseLocationRequest(BaseModel):
    lat: float = Field(ge=-90, le=90)
    lng: float = Field(ge=-180, le=180)

@app.get('/api/health')
def health():
    return {'status': 'ok', 'db': 'configured' if os.getenv('DATABASE_URL') else 'demo', 'version': app.version}


def _location_from_nominatim(item: dict[str, Any]) -> dict[str, Any]:
    address = item.get('address') or {}
    return {
        'displayName': item.get('display_name') or 'Selected location',
        'lat': float(item['lat']),
        'lng': float(item['lon']),
        'state': address.get('state') or '',
        'district': address.get('state_district') or address.get('county') or '',
        'village': address.get('village') or address.get('town') or address.get('city') or address.get('municipality') or address.get('suburb') or '',
        'source': 'Nominatim / OpenStreetMap',
    }


def _nominatim_get(client: httpx.Client, params: dict[str, Any]) -> list[dict[str, Any]]:
    response = client.get('https://nominatim.openstreetmap.org/search', params=params)
    response.raise_for_status()
    payload = response.json()
    return payload if isinstance(payload, list) else []


@app.post('/api/location/search')
def location_search(request: LocationSearchRequest):
    query = request.query.strip()
    headers = {'User-Agent': 'SahajVyapar/0.3 contact: project-owner', 'Accept': 'application/json'}
    try:
        with httpx.Client(timeout=12, headers=headers) as client:
            if re.fullmatch(r'\d{6}', query):
                postal = client.get(f'https://api.postalpincode.in/pincode/{query}')
                postal.raise_for_status()
                postal_payload = postal.json()
                offices = postal_payload[0].get('PostOffice') if isinstance(postal_payload, list) and postal_payload else None
                if not offices:
                    raise HTTPException(404, detail={'code': 'PIN_NOT_FOUND', 'message': 'No Indian postal locality was found for this PIN code.'})
                locations = []
                for office in offices[:10]:
                    name = ', '.join(filter(None, [office.get('Name'), office.get('District'), office.get('State'), 'India']))
                    matches = _nominatim_get(client, {'q': name, 'format': 'jsonv2', 'addressdetails': 1, 'limit': 1, 'countrycodes': 'in'})
                    if matches:
                        location = _location_from_nominatim(matches[0])
                        location['postalName'] = office.get('Name') or ''
                        locations.append(location)
                if not locations:
                    raise HTTPException(404, detail={'code': 'PIN_GEOCODE_FAILED', 'message': 'The PIN code exists, but its locality could not be mapped to coordinates.'})
                return {'locations': locations, 'source': 'India Post + Nominatim / OpenStreetMap'}
            matches = _nominatim_get(client, {'q': f'{query}, India', 'format': 'jsonv2', 'addressdetails': 1, 'limit': 5, 'countrycodes': 'in'})
            locations = [_location_from_nominatim(item) for item in matches]
            if not locations:
                raise HTTPException(404, detail={'code': 'LOCATION_NOT_FOUND', 'message': 'No Indian location matched that search.'})
            return {'locations': locations, 'source': 'Nominatim / OpenStreetMap'}
    except HTTPException:
        raise
    except (httpx.HTTPError, ValueError) as exc:
        raise HTTPException(503, detail={'code': 'GEOCODING_UNAVAILABLE', 'message': 'Location search is temporarily unavailable.', 'error': str(exc)}) from exc


@app.post('/api/location/reverse')
def reverse_location(request: ReverseLocationRequest):
    try:
        response = httpx.get('https://nominatim.openstreetmap.org/reverse', params={'lat': request.lat, 'lon': request.lng, 'format': 'jsonv2', 'addressdetails': 1, 'zoom': 18}, headers={'User-Agent': 'SahajVyapar/0.3 contact: project-owner', 'Accept': 'application/json'}, timeout=12)
        response.raise_for_status()
        payload = response.json()
        if not isinstance(payload, dict) or not payload.get('lat') or not payload.get('lon'):
            raise HTTPException(404, detail={'code': 'REVERSE_NOT_FOUND', 'message': 'No readable address was found for this location.'})
        return _location_from_nominatim(payload)
    except HTTPException:
        raise
    except (httpx.HTTPError, ValueError) as exc:
        raise HTTPException(503, detail={'code': 'GEOCODING_UNAVAILABLE', 'message': 'Address lookup is temporarily unavailable.', 'error': str(exc)}) from exc

@app.get('/api/config/scheme')
def scheme():
    return {'marginRatio': float(MARGIN_RATIO), 'agencyShare': float(AGENCY_SHARE), 'microFinanceLimit': float(MICRO_FINANCE_LIMIT), 'termLoanMax': float(TERM_LOAN_MAX), 'defaultInterestRate': float(DEFAULT_INTEREST_RATE), 'defaultTenureMonths': DEFAULT_TENURE_MONTHS, 'defaultMoratoriumMonths': DEFAULT_MORATORIUM_MONTHS, 'isPlaceholder': True}

@app.get('/api/categories')
def categories():
    return CATEGORIES

@app.post('/api/finance/classify')
def finance_classify(request: ClassifyRequest):
    try:
        return classify_loan(request.marginCapital)
    except ValueError as exc:
        raise HTTPException(422, detail={'code': 'INVALID_MARGIN', 'message': str(exc)}) from exc

@app.post('/api/finance/calculate')
def finance_calculate(request: FinanceRequest):
    try:
        return calculate_emi(request.principal, request.annualRate, request.tenureMonths, request.moratoriumMonths, request.monthlyIncome)
    except ValueError as exc:
        raise HTTPException(422, detail={'code': 'INVALID_FINANCE', 'message': str(exc)}) from exc


def _distance_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    radius = 6371.0088
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return radius * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def _tag_type(tags: dict[str, Any], requested: str) -> str:
    for key in ('shop', 'amenity', 'craft', 'office', 'tourism'):
        if tags.get(key):
            return str(tags[key]).replace('_', ' ').title()
    return requested or 'Named place'


OVERPASS_ENDPOINTS = (
    'https://maps.vk.com/osm/tools/overpass/api/interpreter',
    'https://overpass.private.coffee/api/interpreter',
    'https://overpass-api.de/api/interpreter',
)


def _safe_overpass_detail(response: httpx.Response) -> str:
    body = ' '.join(response.text.split())
    return body[:320] if body else '<empty response body>'


def _query_overpass(query: str) -> tuple[dict[str, Any] | None, str | None, str | None]:
    """Run one small query at a time and keep provider failures distinguishable."""
    failures: list[str] = []
    timeout = httpx.Timeout(24.0, connect=5.0, write=8.0, pool=5.0)
    headers = {'User-Agent': 'SahajVyapar/0.3 contact: project-owner', 'Accept': 'application/json'}
    # Endpoint order is deliberate: this is a bounded sequential fallback,
    # not a fan-out that sends duplicate requests to public infrastructure.
    with httpx.Client(timeout=timeout, headers=headers) as client:
        for endpoint in OVERPASS_ENDPOINTS:
            try:
                response = client.post(endpoint, data={'data': query})
            except httpx.TimeoutException as exc:
                detail = f'{type(exc).__name__}: request timed out'
                failures.append(f'{endpoint}: {detail}')
                market_logger.warning('Overpass timeout endpoint=%s detail=%s', endpoint, detail)
                continue
            except httpx.HTTPError as exc:
                detail = f'{type(exc).__name__}: {str(exc)[:240]}'
                failures.append(f'{endpoint}: {detail}')
                market_logger.warning('Overpass transport failure endpoint=%s detail=%s', endpoint, detail)
                continue

            if response.status_code >= 400:
                detail = _safe_overpass_detail(response)
                failures.append(f'{endpoint}: HTTP {response.status_code}: {detail}')
                market_logger.warning('Overpass HTTP failure endpoint=%s status=%s detail=%s', endpoint, response.status_code, detail)
                continue

            try:
                candidate = response.json()
            except ValueError:
                detail = _safe_overpass_detail(response)
                failures.append(f'{endpoint}: HTTP {response.status_code} non-JSON response: {detail}')
                market_logger.warning('Overpass non-JSON response endpoint=%s status=%s content_type=%s detail=%s', endpoint, response.status_code, response.headers.get('content-type'), detail)
                continue

            if not isinstance(candidate, dict) or not isinstance(candidate.get('elements'), list):
                detail = f'HTTP {response.status_code} JSON did not contain an elements array'
                failures.append(f'{endpoint}: {detail}')
                market_logger.warning('Overpass invalid JSON endpoint=%s status=%s detail=%s', endpoint, response.status_code, detail)
                continue

            market_logger.info('Overpass success endpoint=%s status=%s elements=%s', endpoint, response.status_code, len(candidate['elements']))
            return candidate, endpoint, None
    return None, None, '; '.join(failures) or 'No Overpass response.'


def find_competitors(request: MarketRequest) -> dict[str, Any]:
    radius_m = round(request.radiusKm * 1000)
    category_filters = {
        'grocery': '["shop"~"supermarket|convenience|general|grocery|retail|department_store"]',
        'tailoring': '["shop"="tailor"]',
        'dairy': '["shop"~"dairy|farm|cheese"]',
        'poultry': '["shop"~"farm|poultry|agrarian"]',
        'tea': '["amenity"~"cafe|fast_food"]',
        'vegetable': '["shop"~"greengrocer|farm|vegetable"]',
        'repair': '["shop"~"electronics|mobile_phone|bicycle|car_repair|computer"]',
        'stall': '["shop"~"kiosk|convenience|general|street_vendor"]',
    }
    normalized_category = request.category.lower().replace('_', ' ').replace('-', ' ')
    category_key = next((key for key in category_filters if key in normalized_category), '')
    tag_filter = category_filters.get(category_key, '["shop"]')
    query = f'''[out:json][timeout:20];nwr(around:{radius_m},{request.lat:.7f},{request.lng:.7f})["name"]{tag_filter};out center tags;'''
    market_logger.info('Overpass lookup lat=%s lng=%s radius_m=%s category=%s category_key=%s query=%s', request.lat, request.lng, radius_m, request.category, category_key or 'default-shop', query)
    payload, provider_endpoint, last_error = _query_overpass(query)
    if payload is None:
        return {'competitors': [], 'source': 'OpenStreetMap Overpass API', 'dataQuality': 'UNAVAILABLE', 'radiusKm': request.radiusKm, 'message': 'Unable to fetch live business data. Please try again.', 'error': last_error}

    seen: set[tuple[str, float, float]] = set()
    competitors: list[dict[str, Any]] = []
    for element in payload.get('elements', []):
        tags = element.get('tags') or {}
        name = tags.get('name')
        center = element.get('center') or {}
        lat = element.get('lat', center.get('lat'))
        lng = element.get('lon', center.get('lon'))
        if not name or lat is None or lng is None:
            continue
        key = (str(name).strip().lower(), round(float(lat), 5), round(float(lng), 5))
        if key in seen:
            continue
        seen.add(key)
        distance = _distance_km(request.lat, request.lng, float(lat), float(lng))
        address = ', '.join(filter(None, [tags.get('addr:housenumber'), tags.get('addr:street'), tags.get('addr:suburb'), tags.get('addr:city'), tags.get('addr:postcode')]))
        competitors.append({'id': f"osm-{element.get('type')}-{element.get('id')}", 'name': str(name), 'distance': round(distance, 2), 'lat': float(lat), 'lng': float(lng), 'type': _tag_type(tags, request.category), 'address': address or 'Address not available', 'source': 'OpenStreetMap'})
    competitors.sort(key=lambda item: item['distance'])
    return {'competitors': competitors, 'source': 'OpenStreetMap Overpass API', 'dataQuality': 'GOOD' if competitors else 'LIMITED', 'radiusKm': request.radiusKm, 'message': None if competitors else 'No verified businesses found within the selected radius.', 'providerEndpoint': provider_endpoint}

@app.post('/api/market/competitors')
def market_competitors(request: MarketRequest):
    return find_competitors(request)


def build_analysis(request: AnalysisRequest) -> dict[str, Any]:
    category = next((item for item in CATEGORIES if item['id'] == request.categoryId), None)
    if not category:
        raise ValueError('Unknown category')
    classified = classify_loan(request.marginCapital)
    finance = calculate_emi(Decimal(str(classified['loanAmount'])), DEFAULT_INTEREST_RATE, DEFAULT_TENURE_MONTHS, DEFAULT_MORATORIUM_MONTHS)
    market = {'competitors': [], 'level': 'LIMITED', 'demandIndex': 0, 'dataQuality': 'UNAVAILABLE', 'radiusKm': 3, 'source': 'OpenStreetMap Overpass API', 'message': 'Open the Market & Map tab to fetch live nearby-business data.'}
    capital = 82 if request.marginCapital >= Decimal('25000') else 54
    repayment = 76 if finance['emi'] / max(1, classified['projectCost'] / 10) < 0.15 else 62
    demand, competition = 68, 55
    score = round(demand * .28 + competition * .22 + capital * .20 + repayment * .20 + 72 * .10)
    verdict = 'FEASIBLE' if score >= 70 else 'RISKY' if score >= 40 else 'NOT_RECOMMENDED'
    monthly_margin = max(3500, round(classified['projectCost'] * .16))
    break_even = math.ceil(classified['projectCost'] / monthly_margin)
    return {'id': str(uuid.uuid4()), 'location': {'state': request.state, 'district': request.district, 'village': request.village, 'lat': request.lat, 'lng': request.lng}, 'category': category, 'projectCost': classified['projectCost'], 'loanAmount': classified['loanAmount'], 'loanType': classified['loanType'], 'feasibility': {'score': score, 'verdict': verdict, 'factors': [{'label': 'Demand', 'score': demand, 'tone': 'estimate'}, {'label': 'Competition', 'score': competition, 'tone': 'estimate'}, {'label': 'Capital fit', 'score': capital, 'tone': 'good'}, {'label': 'Repayment', 'score': repayment, 'tone': 'good'}, {'label': 'Seasonality', 'score': 72, 'tone': 'estimate'}], 'reasons': ['Local demand is an estimate until you validate footfall.', 'Your margin can support a cautious launch.', 'Confirm supplier pricing and footfall before borrowing.']}, 'market': market, 'pricing': {'low': round(category['price'] * .9), 'high': round(category['price'] * 1.15), 'localAverage': category['price'], 'marginPercent': category['margin'], 'breakEvenMonths': break_even, 'cumulative': [{'month': month, 'profit': round(monthly_margin * month - classified['projectCost'])} for month in range(1, 19)]}, 'swot': {'strengths': ['Clear local need', 'Simple first offer', 'Manageable starting scale'], 'weaknesses': ['Limited starting buffer', 'Supplier prices can move'], 'opportunities': ['Repeat customers', 'Add delivery or bundles'], 'threats': ['Nearby established sellers', 'Seasonal demand changes'], 'source': 'TEMPLATE'}, 'finance': finance, 'createdAt': datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')}

@app.post('/api/analyses')
def create_analysis(request: AnalysisRequest):
    try:
        result = build_analysis(request)
    except ValueError as exc:
        raise HTTPException(422, detail={'code': 'INVALID_ANALYSIS', 'message': str(exc)}) from exc
    ANALYSES[result['id']] = result
    return result

@app.get('/api/analyses/{analysis_id}')
def get_analysis(analysis_id: str):
    if analysis_id not in ANALYSES:
        raise HTTPException(404, detail={'code': 'NOT_FOUND', 'message': 'Analysis not found'})
    return ANALYSES[analysis_id]

@app.get('/api/analyses')
def list_analyses():
    return list(ANALYSES.values())

@app.post('/api/compare')
def compare(request: CompareRequest):
    location = request.location
    return {'results': [build_analysis(AnalysisRequest(state=location.get('state', 'Karnataka'), district=location.get('district', 'Bengaluru Rural'), village=location.get('village', 'Devanahalli'), lat=location.get('lat', 13.2443), lng=location.get('lng', 77.7114), marginCapital=request.marginCapital, categoryId=category_id, language=request.language)) for category_id in request.categoryIds]}

@app.post('/api/analyses/{analysis_id}/report')
def create_report(analysis_id: str, payload: dict[str, Any] | None = None):
    result = ANALYSES.get(analysis_id) or payload
    if not result:
        raise HTTPException(404, detail={'code': 'NOT_FOUND', 'message': 'Analysis not found'})
    pdf = build_business_report(result)
    filename = f"Sahaj_Vyapar_Business_Report_{analysis_id[:8]}.pdf"
    return Response(content=pdf, media_type='application/pdf', headers={'Content-Disposition': f'attachment; filename="{filename}"'})

@app.get('/api/reports')
def reports():
    return list(ANALYSES.values())

@app.get('/api/reports/{report_id}/download')
def download_report(report_id: str):
    result = ANALYSES.get(report_id)
    if not result:
        raise HTTPException(404, detail={'code': 'NOT_FOUND', 'message': 'Report not found'})
    pdf = build_business_report(result)
    return Response(content=pdf, media_type='application/pdf', headers={'Content-Disposition': 'attachment; filename="Sahaj_Vyapar_Business_Report.pdf"'})

@app.post('/api/voice/intent')
def voice_intent(payload: dict[str, str]):
    text = payload.get('text', '').lower()
    if re.search(r'finance|loan|emi|वित्त|ऋण|ಹಣಕಾಸು|ಸಾಲ', text):
        intent = 'SHOW_FINANCE'
    elif re.search(r'start|analyse|analysis|शुरू|विश्लेषण|ಪ್ರಾರಂಭ|ವಿಶ್ಲೇಷಣೆ', text):
        intent = 'START_ANALYSIS'
    else:
        intent = 'UNKNOWN'
    return {'intent': intent, 'confidence': 0.92 if intent != 'UNKNOWN' else 0.38}

DIST = Path(__file__).resolve().parents[2] / 'dist'
if DIST.exists():
    @app.get('/{full_path:path}', include_in_schema=False)
    def frontend_fallback(full_path: str):
        candidate = DIST / full_path
        if candidate.is_file():
            return FileResponse(candidate)
        return FileResponse(DIST / 'index.html')
