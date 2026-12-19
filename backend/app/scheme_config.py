from decimal import Decimal

MARGIN_RATIO = Decimal('0.10')
AGENCY_SHARE = Decimal('0.90')
MICRO_FINANCE_LIMIT = Decimal('140000')
TERM_LOAN_MAX = Decimal('5000000')
DEFAULT_INTEREST_RATE = Decimal('11.5')  # illustrative placeholder
DEFAULT_TENURE_MONTHS = 60  # illustrative placeholder
DEFAULT_MORATORIUM_MONTHS = 3  # illustrative placeholder
AFFORDABILITY_COMFORTABLE = Decimal('0.30')
AFFORDABILITY_WATCH = Decimal('0.50')
SCORING_WEIGHTS = {'demand': Decimal('0.28'), 'competition': Decimal('0.22'), 'capital': Decimal('0.20'), 'repayment': Decimal('0.20'), 'seasonality': Decimal('0.10')}
