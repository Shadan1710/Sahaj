from decimal import Decimal
from pathlib import Path

from app.main import AnalysisRequest, build_analysis
from app.services.report import build_business_report


def test_analysis_starts_without_fabricated_competitors():
    result = build_analysis(AnalysisRequest(state='Karnataka', district='Bengaluru Rural', village='Devanahalli', lat=13.2443, lng=77.7114, marginCapital=Decimal('50000'), categoryId='grocery'))
    assert result['market']['competitors'] == []
    assert result['market']['dataQuality'] == 'UNAVAILABLE'
    assert result['market']['source'] == 'OpenStreetMap Overpass API'


def test_report_is_a_readable_multi_page_pdf(tmp_path: Path):
    result = build_analysis(AnalysisRequest(state='Karnataka', district='Bengaluru Rural', village='Devanahalli', lat=13.2443, lng=77.7114, marginCapital=Decimal('50000'), categoryId='grocery'))
    pdf = build_business_report(result)
    output = tmp_path / 'Sahaj_Vyapar_Business_Report.pdf'
    output.write_bytes(pdf)
    assert pdf.startswith(b'%PDF-')
    assert len(pdf) > 10_000
    assert output.exists()
