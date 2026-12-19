from __future__ import annotations

from io import BytesIO
from pathlib import Path
from typing import Any

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

FOREST = colors.HexColor('#14532D')
SAFFRON = colors.HexColor('#F59E0B')
INK = colors.HexColor('#1F2937')
MUTED = colors.HexColor('#6B7280')
PALE = colors.HexColor('#F1F8F2')


def _font_name() -> str:
    candidates = [
        '/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf',
        '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
        '/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf',
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            try:
                pdfmetrics.registerFont(TTFont('SahajSans', candidate))
                return 'SahajSans'
            except Exception:
                pass
    return 'Helvetica'


def _safe(value: Any, fallback: str = 'Not available') -> str:
    if value is None or value == '':
        return fallback
    return str(value)


def _money(value: Any) -> str:
    try:
        return f"₹{float(value):,.0f}"
    except (TypeError, ValueError):
        return 'Not available'


def _section(title: str, styles: Any) -> list[Any]:
    return [Paragraph(title, styles['SVHeading2']), Spacer(1, 4 * mm)]


def build_business_report(result: dict[str, Any]) -> bytes:
    font = _font_name()
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle('Brand', parent=styles['Title'], fontName=font, fontSize=25, leading=30, textColor=FOREST, alignment=TA_CENTER, spaceAfter=8 * mm))
    styles.add(ParagraphStyle('CoverMeta', parent=styles['Normal'], fontName=font, fontSize=12, leading=18, textColor=INK, alignment=TA_CENTER))
    styles.add(ParagraphStyle('SVHeading2', parent=styles['Heading2'], fontName=font, fontSize=16, leading=20, textColor=FOREST, spaceBefore=3 * mm, spaceAfter=3 * mm))
    styles.add(ParagraphStyle('SVHeading3', parent=styles['Heading3'], fontName=font, fontSize=11, leading=14, textColor=FOREST, spaceBefore=2 * mm, spaceAfter=2 * mm))
    styles.add(ParagraphStyle('SVBody', parent=styles['BodyText'], fontName=font, fontSize=9.5, leading=14, textColor=INK, spaceAfter=3 * mm))
    styles.add(ParagraphStyle('SVSmall', parent=styles['BodyText'], fontName=font, fontSize=8, leading=11, textColor=MUTED))
    styles.add(ParagraphStyle('SVCell', parent=styles['BodyText'], fontName=font, fontSize=8.5, leading=11, textColor=INK))
    styles.add(ParagraphStyle('SVHeaderCell', parent=styles['BodyText'], fontName=font, fontSize=8.5, leading=11, textColor=colors.white))

    location = result.get('location') or {}
    category = result.get('category') or {}
    market = result.get('market') or {}
    finance = result.get('finance') or {}
    feasibility = result.get('feasibility') or {}
    pricing = result.get('pricing') or {}
    swot = result.get('swot') or {}
    competitors = market.get('competitors') or []
    business_name = _safe(category.get('name', {}).get('en'), 'Proposed business')
    place = ', '.join(filter(None, [_safe(location.get('village'), ''), _safe(location.get('district'), ''), _safe(location.get('state'), '')]))
    generated = _safe(result.get('createdAt'), 'Date not available')[:10]

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=18 * mm, leftMargin=18 * mm, topMargin=20 * mm, bottomMargin=18 * mm, title=f'Sahaj Vyapar - {business_name}', author='Sahaj Vyapar')

    def header_footer(canvas, document):
        canvas.saveState()
        width, height = A4
        if document.page > 1:
            canvas.setStrokeColor(colors.HexColor('#D7E5DA'))
            canvas.line(18 * mm, height - 14 * mm, width - 18 * mm, height - 14 * mm)
            canvas.setFont(font, 8)
            canvas.setFillColor(FOREST)
            canvas.drawString(18 * mm, height - 11 * mm, 'Sahaj Vyapar')
            canvas.setFillColor(MUTED)
            canvas.drawRightString(width - 18 * mm, height - 11 * mm, business_name)
        canvas.setStrokeColor(colors.HexColor('#D7E5DA'))
        canvas.line(18 * mm, 13 * mm, width - 18 * mm, 13 * mm)
        canvas.setFont(font, 8)
        canvas.setFillColor(MUTED)
        canvas.drawString(18 * mm, 8 * mm, 'Calculated figures are estimates unless marked as actual data.')
        canvas.drawRightString(width - 18 * mm, 8 * mm, f'Page {document.page}')
        canvas.restoreState()

    story: list[Any] = []
    story += [Spacer(1, 30 * mm), Paragraph('SAHAJ VYAPAR', styles['Brand']), Paragraph('Business Advisor Report', styles['SVHeading2']), Spacer(1, 12 * mm)]
    story += [Paragraph(f'<b>{business_name}</b>', styles['CoverMeta']), Paragraph(_safe(category.get('name', {}).get('en')), styles['CoverMeta']), Spacer(1, 6 * mm), Paragraph(place, styles['CoverMeta']), Paragraph(f'Report generated: {generated}', styles['CoverMeta']), Spacer(1, 22 * mm), Paragraph('A practical planning report for rural entrepreneurs in India.', styles['CoverMeta']), PageBreak()]

    story += _section('1. Executive Summary', styles)
    verdict = _safe(feasibility.get('verdict'))
    score = _safe(feasibility.get('score'))
    story.append(Paragraph(f'This report evaluates a proposed <b>{business_name}</b> at <b>{place}</b>. The calculated feasibility score is <b>{score}/100</b>, with a current assessment of <b>{verdict}</b>.', styles['SVBody']))
    reasons = feasibility.get('reasons') or []
    story.append(Paragraph(' '.join(map(str, reasons)) if reasons else 'No narrative summary is available for this analysis.', styles['SVBody']))

    story += _section('2. Business Overview', styles)
    story.append(Paragraph(f"Proposed business: <b>{business_name}</b>. Operating location: <b>{place}</b>. The selected category is used for indicative pricing and feasibility calculations; confirm licensing, supplier terms and local demand before launch.", styles['SVBody']))

    story += _section('3. Local Market Research', styles)
    story.append(Paragraph(f"Nearby business data source: <b>{_safe(market.get('source'), 'Not available')}</b>. Data status: <b>{_safe(market.get('dataQuality'), 'LIMITED')}</b>. Search radius: <b>{_safe(market.get('radiusKm'), 'Not available')} km</b>.", styles['SVBody']))
    market_rows = [[Paragraph('<b>Business</b>', styles['SVHeaderCell']), Paragraph('<b>Category</b>', styles['SVHeaderCell']), Paragraph('<b>Distance</b>', styles['SVHeaderCell']), Paragraph('<b>Address</b>', styles['SVHeaderCell'])]]
    for item in competitors:
        market_rows.append([Paragraph(_safe(item.get('name')), styles['SVCell']), Paragraph(_safe(item.get('type')), styles['SVCell']), Paragraph(f"{_safe(item.get('distance'))} km", styles['SVCell']), Paragraph(_safe(item.get('address')), styles['SVCell'])])
    if len(market_rows) == 1:
        market_rows.append([Paragraph('No nearby business data available', styles['SVCell']), Paragraph('—', styles['SVCell']), Paragraph('—', styles['SVCell']), Paragraph('Try another radius or location', styles['SVCell'])])
    table = Table(market_rows, colWidths=[43 * mm, 35 * mm, 25 * mm, 65 * mm], repeatRows=1)
    table.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), FOREST), ('TEXTCOLOR', (0, 0), (-1, 0), colors.white), ('GRID', (0, 0), (-1, -1), .25, colors.HexColor('#D7E5DA')), ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, PALE]), ('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 6), ('RIGHTPADDING', (0, 0), (-1, -1), 6), ('TOPPADDING', (0, 0), (-1, -1), 5), ('BOTTOMPADDING', (0, 0), (-1, -1), 5)]))
    story += [table, Spacer(1, 4 * mm), Paragraph(f"Demand index: <b>{_safe(market.get('demandIndex'))}/100</b>. Competition level: <b>{_safe(market.get('level'))}</b>.", styles['SVBody'])]

    story += _section('4. Nearby Competitor Analysis', styles)
    story.append(Paragraph(f"The report includes {len(competitors)} named businesses returned by the live location provider. A zero count means the provider returned no named records; it is not a claim that no businesses exist.", styles['SVBody']))

    story += _section('5. Feasibility Analysis', styles)
    story.append(Paragraph(f"The calculated project cost is <b>{_money(result.get('projectCost'))}</b>. Key feasibility factors are shown below.", styles['SVBody']))
    factor_rows = [[Paragraph('<b>Factor</b>', styles['SVHeaderCell']), Paragraph('<b>Score</b>', styles['SVHeaderCell']), Paragraph('<b>Interpretation</b>', styles['SVHeaderCell'])]]
    for factor in feasibility.get('factors') or []:
        factor_rows.append([Paragraph(_safe(factor.get('label')), styles['SVCell']), Paragraph(_safe(factor.get('score')), styles['SVCell']), Paragraph(_safe(factor.get('tone')), styles['SVCell'])])
    story.append(Table(factor_rows, colWidths=[55 * mm, 25 * mm, 88 * mm], style=TableStyle([('BACKGROUND', (0, 0), (-1, 0), FOREST), ('TEXTCOLOR', (0, 0), (-1, 0), colors.white), ('GRID', (0, 0), (-1, -1), .25, colors.HexColor('#D7E5DA')), ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, PALE])])) )
    story.append(Paragraph('Required resources and risks should be confirmed locally before borrowing or committing capital. This report does not replace local due diligence.', styles['SVBody']))

    story += _section('6. SWOT Analysis', styles)
    swot_rows = [[Paragraph('<b>Strengths</b>', styles['SVCell']), Paragraph('<b>Weaknesses</b>', styles['SVCell'])], [Paragraph('<br/>'.join(map(str, swot.get('strengths') or ['Not available'])), styles['SVCell']), Paragraph('<br/>'.join(map(str, swot.get('weaknesses') or ['Not available'])), styles['SVCell'])], [Paragraph('<b>Opportunities</b>', styles['SVCell']), Paragraph('<b>Threats</b>', styles['SVCell'])], [Paragraph('<br/>'.join(map(str, swot.get('opportunities') or ['Not available'])), styles['SVCell']), Paragraph('<br/>'.join(map(str, swot.get('threats') or ['Not available'])), styles['SVCell'])]]
    story.append(Table(swot_rows, colWidths=[84 * mm, 84 * mm], style=TableStyle([('BACKGROUND', (0, 0), (-1, 0), PALE), ('BACKGROUND', (0, 2), (-1, 2), PALE), ('BOX', (0, 0), (-1, -1), .5, colors.HexColor('#D7E5DA')), ('INNERGRID', (0, 0), (-1, -1), .25, colors.HexColor('#D7E5DA')), ('VALIGN', (0, 0), (-1, -1), 'TOP'), ('PADDING', (0, 0), (-1, -1), 7)])))

    story += _section('7. Investment and Financial Planning', styles)
    finance_rows = [[Paragraph('<b>Metric</b>', styles['SVHeaderCell']), Paragraph('<b>Value</b>', styles['SVHeaderCell']), Paragraph('<b>Status</b>', styles['SVHeaderCell'])], [Paragraph('Initial project cost', styles['SVCell']), Paragraph(_money(result.get('projectCost')), styles['SVCell']), Paragraph('Calculated', styles['SVCell'])], [Paragraph('Loan amount', styles['SVCell']), Paragraph(_money(result.get('loanAmount')), styles['SVCell']), Paragraph('Calculated', styles['SVCell'])], [Paragraph('Monthly EMI', styles['SVCell']), Paragraph(_money(finance.get('emi')), styles['SVCell']), Paragraph('Calculated', styles['SVCell'])], [Paragraph('Total interest', styles['SVCell']), Paragraph(_money(finance.get('totalInterest')), styles['SVCell']), Paragraph('Calculated', styles['SVCell'])], [Paragraph('Suggested price range', styles['SVCell']), Paragraph(f"{_money(pricing.get('low'))} – {_money(pricing.get('high'))}", styles['SVCell']), Paragraph('Estimate', styles['SVCell'])], [Paragraph('Break-even period', styles['SVCell']), Paragraph(f"{_safe(pricing.get('breakEvenMonths'))} months", styles['SVCell']), Paragraph('Estimate', styles['SVCell'])]]
    story.append(Table(finance_rows, colWidths=[70 * mm, 55 * mm, 43 * mm], style=TableStyle([('BACKGROUND', (0, 0), (-1, 0), FOREST), ('TEXTCOLOR', (0, 0), (-1, 0), colors.white), ('GRID', (0, 0), (-1, -1), .25, colors.HexColor('#D7E5DA')), ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, PALE]), ('PADDING', (0, 0), (-1, -1), 6)])))

    story += _section('8. Revenue and Expense Estimates', styles)
    monthly_profit = None
    cumulative = pricing.get('cumulative') or []
    if cumulative:
        monthly_profit = cumulative[0].get('profit')
    story.append(Paragraph(f"Indicative first-month result: <b>{_money(monthly_profit)}</b> after the modelled project-cost allocation. This is an estimate, not an observed revenue or expense record. Validate daily sales, gross margin, rent, staffing, utilities and wastage locally.", styles['SVBody']))

    story += _section('9. Pricing Recommendations', styles)
    story.append(Paragraph(f"Suggested range: <b>{_money(pricing.get('low'))} – {_money(pricing.get('high'))}</b>. Local benchmark: <b>{_money(pricing.get('localAverage'))}</b>. Indicative margin: <b>{_safe(pricing.get('marginPercent'))}%</b>. These are estimates based on the selected business category and should be validated with supplier and customer prices.", styles['SVBody']))

    story += _section('10. Loan and EMI Estimates', styles)
    story.append(Paragraph(f"Indicative loan amount: <b>{_money(result.get('loanAmount'))}</b>. Monthly EMI: <b>{_money(finance.get('emi'))}</b>. Total interest: <b>{_money(finance.get('totalInterest'))}</b>. These values are calculated from the configured scheme assumptions and are not a lender offer.", styles['SVBody']))

    story += _section('11. Break-even Analysis', styles)
    story.append(Paragraph(f"Estimated break-even period: <b>{_safe(pricing.get('breakEvenMonths'))} months</b>. The estimate is based on the modelled project cost and monthly margin; it should be replaced with actual sales and expense records after launch.", styles['SVBody']))

    story += _section('12. Risks and Recommendations', styles)
    story.append(Paragraph('Key risks include uncertain footfall, changing supplier prices, seasonal demand, local competition, compliance requirements and repayment pressure. Start at a manageable scale, obtain written supplier quotations, verify local permissions and monitor weekly cash flow.', styles['SVBody']))

    story += _section('13. Final Conclusion', styles)
    story.append(Paragraph(f"The current model assessment is <b>{verdict}</b>. Before launch, verify actual footfall, supplier quotations, licensing requirements, competitor pricing, and repayment capacity. Recommended next step: validate the assumptions with at least three local observations and one written supplier quote.", styles['SVBody']))
    story.append(Spacer(1, 8 * mm))
    story.append(Paragraph('Data note: competitor records are returned from live location data when available. Financial values are deterministic calculations or clearly labeled estimates; unavailable external data is not fabricated.', styles['SVSmall']))

    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    return buffer.getvalue()
