from decimal import Decimal, ROUND_HALF_UP
from app.scheme_config import AGENCY_SHARE, MARGIN_RATIO, MICRO_FINANCE_LIMIT, TERM_LOAN_MAX

def money(value: Decimal) -> Decimal:
    return value.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

def classify_loan(margin_capital: Decimal) -> dict:
    if margin_capital <= 0:
        raise ValueError('Margin capital must be positive')
    project_cost = money(margin_capital / MARGIN_RATIO)
    loan_amount = money(project_cost * AGENCY_SHARE)
    if loan_amount <= MICRO_FINANCE_LIMIT:
        loan_type = 'MICRO_FINANCE'
    elif loan_amount <= TERM_LOAN_MAX:
        loan_type = 'TERM_LOAN'
    else:
        loan_type = 'OUT_OF_RANGE'
    return {'projectCost': float(project_cost), 'loanAmount': float(loan_amount), 'loanType': loan_type, 'inRange': loan_type != 'OUT_OF_RANGE'}
