from decimal import Decimal, ROUND_HALF_UP
from app.scheme_config import AFFORDABILITY_COMFORTABLE, AFFORDABILITY_WATCH

def q(value: Decimal) -> Decimal:
    return value.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

def calculate_emi(principal: Decimal, annual_rate: Decimal, tenure_months: int, moratorium_months: int, monthly_income: Decimal | None = None) -> dict:
    if principal <= 0 or annual_rate < 0 or tenure_months <= 0 or moratorium_months < 0 or moratorium_months >= tenure_months:
        raise ValueError('Please check the finance inputs')
    rate = annual_rate / Decimal('1200')
    repayment_months = tenure_months - moratorium_months
    if rate == 0:
        emi = principal / Decimal(repayment_months)
    else:
        factor = (Decimal(1) + rate) ** repayment_months
        emi = principal * rate * factor / (factor - Decimal(1))
    balance = principal
    total_interest = Decimal(0)
    schedule = []
    for month in range(1, tenure_months + 1):
        interest = balance * rate
        if month <= moratorium_months:
            balance += interest
            total_interest += interest
            schedule.append({'month': month, 'payment': 0, 'principal': 0, 'interest': float(q(interest)), 'balance': float(q(balance)), 'moratorium': True})
        else:
            payment = balance + interest if month == tenure_months else emi
            principal_paid = min(balance, payment - interest)
            balance = max(Decimal(0), balance - principal_paid)
            total_interest += interest
            schedule.append({'month': month, 'payment': float(q(payment)), 'principal': float(q(principal_paid)), 'interest': float(q(interest)), 'balance': float(q(balance)), 'moratorium': False})
    ratio = emi / monthly_income if monthly_income and monthly_income > 0 else None
    status = 'WATCH' if ratio is None else 'COMFORTABLE' if ratio < AFFORDABILITY_COMFORTABLE else 'WATCH' if ratio <= AFFORDABILITY_WATCH else 'HIGH'
    return {'principal': float(q(principal)), 'annualRate': float(annual_rate), 'tenureMonths': tenure_months, 'moratoriumMonths': moratorium_months, 'emi': float(q(emi)), 'totalInterest': float(q(total_interest)), 'totalPayable': float(q(principal + total_interest)), 'schedule': schedule, 'affordability': {'status': status, 'ratio': float(ratio) if ratio is not None else None}}
