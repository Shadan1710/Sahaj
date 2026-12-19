from decimal import Decimal
from app.services.loan import classify_loan
from app.services.emi import calculate_emi

def test_loan_boundaries():
    assert classify_loan(Decimal('15555.55'))['loanType'] == 'MICRO_FINANCE'
    assert classify_loan(Decimal('15555.56'))['loanType'] == 'TERM_LOAN'
    assert classify_loan(Decimal('555555.55'))['loanType'] == 'TERM_LOAN'
    assert classify_loan(Decimal('555555.56'))['loanType'] == 'OUT_OF_RANGE'

def test_zero_rate_and_schedule_ends_zero():
    plan = calculate_emi(Decimal('120000'), Decimal('0'), 12, 0)
    assert plan['emi'] == 10000
    assert plan['schedule'][-1]['balance'] == 0

def test_moratorium_capitalises_interest():
    plan = calculate_emi(Decimal('120000'), Decimal('12'), 12, 2)
    assert plan['schedule'][0]['moratorium'] is True
    assert plan['schedule'][0]['payment'] == 0
    assert plan['schedule'][-1]['balance'] == 0
