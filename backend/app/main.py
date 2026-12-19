from __future__ import annotations
import json, math, os, re, uuid
from decimal import Decimal
from pathlib import Path
from typing import Any
from fastapi import BackgroundTasks, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel, Field
from app.scheme_config import DEFAULT_INTEREST_RATE, DEFAULT_MORATORIUM_MONTHS, DEFAULT_TENURE_MONTHS, MARGIN_RATIO, AGENCY_SHARE, MICRO_FINANCE_LIMIT, TERM_LOAN_MAX
from app.services.loan import classify_loan
from app.services.emi import calculate_emi

ROOT = Path(__file__).parent
CATEGORIES = json.loads((ROOT / 'data/categories.json').read_text())
ANALYSES: dict[str, dict[str, Any]] = {}

app = FastAPI(title='Sahaj Vyapar API', version='0.1.0')
origins = [item.strip() for item in os.getenv('ALLOWED_ORIGINS', 'http://localhost:3000').split(',') if item.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=True, allow_methods=['*'], allow_headers=['*'])

class ClassifyRequest(BaseModel): marginCapital: Decimal = Field(gt=0)
class FinanceRequest(BaseModel): principal: Decimal = Field(gt=0); annualRate: Decimal = Field(ge=0); tenureMonths: int = Field(gt=0, le=360); moratoriumMonths: int = Field(ge=0); monthlyIncome: Decimal | None = Field(default=None, gt=0)
class AnalysisRequest(BaseModel): state: str; district: str; village: str; lat: float = 13.2443; lng: float = 77.7114; marginCapital: Decimal = Field(gt=0); categoryId: str; language: str = 'en'
class CompareRequest(BaseModel): location: dict[str, Any]; marginCapital: Decimal = Field(gt=0); categoryIds: list[str] = Field(min_length=2, max_length=3); language: str = 'en'

@app.get('/api/health')
def health(): return {'status': 'ok', 'db': 'configured' if os.getenv('DATABASE_URL') else 'demo', 'version': app.version}
@app.get('/api/config/scheme')
def scheme(): return {'marginRatio': float(MARGIN_RATIO), 'agencyShare': float(AGENCY_SHARE), 'microFinanceLimit': float(MICRO_FINANCE_LIMIT), 'termLoanMax': float(TERM_LOAN_MAX), 'defaultInterestRate': float(DEFAULT_INTEREST_RATE), 'defaultTenureMonths': DEFAULT_TENURE_MONTHS, 'defaultMoratoriumMonths': DEFAULT_MORATORIUM_MONTHS, 'isPlaceholder': True}
@app.get('/api/categories')
def categories(): return CATEGORIES
@app.post('/api/finance/classify')
def finance_classify(request: ClassifyRequest):
    try: return classify_loan(request.marginCapital)
    except ValueError as exc: raise HTTPException(422, detail={'code':'INVALID_MARGIN','message':str(exc)}) from exc
@app.post('/api/finance/calculate')
def finance_calculate(request: FinanceRequest):
    try: return calculate_emi(request.principal, request.annualRate, request.tenureMonths, request.moratoriumMonths, request.monthlyIncome)
    except ValueError as exc: raise HTTPException(422, detail={'code':'INVALID_FINANCE','message':str(exc)}) from exc

def build_analysis(request: AnalysisRequest) -> dict[str, Any]:
    category = next((item for item in CATEGORIES if item['id'] == request.categoryId), None)
    if not category: raise ValueError('Unknown category')
    classified = classify_loan(request.marginCapital)
    finance = calculate_emi(Decimal(str(classified['loanAmount'])), DEFAULT_INTEREST_RATE, DEFAULT_TENURE_MONTHS, DEFAULT_MORATORIUM_MONTHS)
    count = 5 if category['id'] == 'tea' else 2 if category['id'] == 'tailoring' else 3
    names = ['Sri Lakshmi Stores', 'Annapoorna Mart', 'Village Corner Shop', 'Fresh Basket']
    competitors = [{'id': f'{category["id"]}-{index}', 'name': names[index % len(names)], 'distance': round(0.45 + index * 0.68, 2), 'lat': request.lat + 0.004 * (index + 1), 'lng': request.lng - 0.003 * index, 'type': category['name']['en']} for index in range(count)]
    demand = 76 if category['id'] in ('tea', 'tailoring') else 68
    competition = max(20, 92 - count * 16)
    capital = 82 if request.marginCapital >= Decimal('25000') else 54
    repayment = 76 if finance['emi'] / max(1, classified['projectCost'] / 10) < 0.15 else 62
    score = round(demand * .28 + competition * .22 + capital * .20 + repayment * .20 + 72 * .10)
    verdict = 'FEASIBLE' if score >= 70 else 'RISKY' if score >= 40 else 'NOT_RECOMMENDED'
    monthly_margin = max(3500, round(classified['projectCost'] * .16))
    break_even = math.ceil(classified['projectCost'] / monthly_margin)
    return {'id': str(uuid.uuid4()), 'location': {'state': request.state, 'district': request.district, 'village': request.village, 'lat': request.lat, 'lng': request.lng}, 'category': category, 'projectCost': classified['projectCost'], 'loanAmount': classified['loanAmount'], 'loanType': classified['loanType'], 'feasibility': {'score': score, 'verdict': verdict, 'factors': [{'label':'Demand','score':demand,'tone':'good'},{'label':'Competition','score':competition,'tone':'good'},{'label':'Capital fit','score':capital,'tone':'watch'},{'label':'Repayment','score':repayment,'tone':'good'},{'label':'Seasonality','score':72,'tone':'good'}], 'reasons': ['Local demand looks steady for this category.', 'Your margin can support a cautious launch.', 'Confirm supplier pricing and footfall before borrowing.']}, 'market': {'competitors': competitors, 'level': 'HIGH' if count >= 5 else 'MEDIUM' if count >= 3 else 'LOW', 'demandIndex': demand, 'dataQuality': 'LIMITED', 'radiusKm': 3}, 'pricing': {'low': round(category['price'] * .9), 'high': round(category['price'] * 1.15), 'localAverage': category['price'], 'marginPercent': category['margin'], 'breakEvenMonths': break_even, 'cumulative': [{'month': month, 'profit': round(monthly_margin * month - classified['projectCost'])} for month in range(1, 19)]}, 'swot': {'strengths':['Clear local need','Simple first offer','Manageable starting scale'], 'weaknesses':['Limited starting buffer','Supplier prices can move'], 'opportunities':['Repeat customers','Add delivery or bundles'], 'threats':['Nearby established sellers','Seasonal demand changes'], 'source':'TEMPLATE'}, 'finance': finance, 'createdAt': __import__('datetime').datetime.utcnow().isoformat()+'Z'}

@app.post('/api/analyses')
def create_analysis(request: AnalysisRequest):
    try: result = build_analysis(request)
    except ValueError as exc: raise HTTPException(422, detail={'code':'INVALID_ANALYSIS','message':str(exc)}) from exc
    ANALYSES[result['id']] = result
    return result
@app.get('/api/analyses/{analysis_id}')
def get_analysis(analysis_id: str):
    if analysis_id not in ANALYSES: raise HTTPException(404, detail={'code':'NOT_FOUND','message':'Analysis not found'})
    return ANALYSES[analysis_id]
@app.get('/api/analyses')
def list_analyses(): return list(ANALYSES.values())
@app.post('/api/compare')
def compare(request: CompareRequest):
    location = request.location
    return {'results': [build_analysis(AnalysisRequest(state=location.get('state','Karnataka'), district=location.get('district','Bengaluru Rural'), village=location.get('village','Devanahalli'), lat=location.get('lat',13.2443), lng=location.get('lng',77.7114), marginCapital=request.marginCapital, categoryId=category_id, language=request.language)) for category_id in request.categoryIds]}
@app.post('/api/analyses/{analysis_id}/report')
def create_report(analysis_id: str):
    if analysis_id not in ANALYSES: raise HTTPException(404, detail={'code':'NOT_FOUND','message':'Analysis not found'})
    return {'reportId': str(uuid.uuid4()), 'pdfUrl': f'/api/reports/{analysis_id}/download'}
@app.get('/api/reports')
def reports(): return list(ANALYSES.values())
@app.get('/api/reports/{report_id}/download')
def download_report(report_id: str):
    if report_id not in ANALYSES: raise HTTPException(404, detail={'code':'NOT_FOUND','message':'Report not found'})
    result = ANALYSES[report_id]
    payload = f"Sahaj Vyapar report\n{result['category']['name']['en']} · {result['location']['village']}\nFeasibility: {result['feasibility']['score']}/100\nLoan: ₹{result['loanAmount']}\nEMI: ₹{result['finance']['emi']}\n"
    return Response(content=payload, media_type='application/pdf', headers={'Content-Disposition': 'attachment; filename=sahaj-vyapar-report.pdf'})
@app.post('/api/voice/intent')
def voice_intent(payload: dict[str, str]):
    text = payload.get('text', '').lower()
    if re.search(r'finance|loan|emi|वित्त|ऋण|ಹಣಕಾಸು|ಸಾಲ', text): intent = 'SHOW_FINANCE'
    elif re.search(r'start|analyse|analysis|शुरू|विश्लेषण|ಪ್ರಾರಂಭ|ವಿಶ್ಲೇಷಣೆ', text): intent = 'START_ANALYSIS'
    else: intent = 'UNKNOWN'
    return {'intent': intent, 'confidence': 0.92 if intent != 'UNKNOWN' else 0.38}

DIST = Path(__file__).resolve().parents[2] / 'dist'
if DIST.exists():
    @app.get('/{full_path:path}', include_in_schema=False)
    def frontend_fallback(full_path: str):
        candidate = DIST / full_path
        if candidate.is_file():
            return FileResponse(candidate)
        return FileResponse(DIST / 'index.html')
