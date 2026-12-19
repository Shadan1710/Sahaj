import type { FinancePlan, LoanType, ScheduleRow } from '../types'

export const SCHEME = { marginRatio: 0.1, agencyShare: 0.9, microLimit: 140000, termMax: 5000000, defaultRate: 11.5, defaultTenure: 60, defaultMoratorium: 3 }

export function classifyLoan(marginCapital: number): { projectCost: number; loanAmount: number; loanType: LoanType; inRange: boolean } {
  if (!Number.isFinite(marginCapital) || marginCapital <= 0) throw new Error('Margin capital must be positive')
  const projectCost = round(marginCapital / SCHEME.marginRatio)
  const loanAmount = round(projectCost * SCHEME.agencyShare)
  const loanType = loanAmount <= SCHEME.microLimit ? 'MICRO_FINANCE' : loanAmount <= SCHEME.termMax ? 'TERM_LOAN' : 'OUT_OF_RANGE'
  return { projectCost, loanAmount, loanType, inRange: loanType !== 'OUT_OF_RANGE' }
}

const round = (value: number) => Math.round((value + Number.EPSILON) * 100) / 100

export function calculateFinance(principal: number, annualRate: number, tenureMonths: number, moratoriumMonths: number, monthlyIncome?: number): FinancePlan {
  if (principal <= 0 || tenureMonths <= 0 || moratoriumMonths < 0 || moratoriumMonths >= tenureMonths) throw new Error('Please check the finance inputs')
  const rate = annualRate / 12 / 100
  const repaymentMonths = tenureMonths - moratoriumMonths
  const emi = rate === 0 ? principal / repaymentMonths : principal * rate * Math.pow(1 + rate, repaymentMonths) / (Math.pow(1 + rate, repaymentMonths) - 1)
  let balance = principal
  const schedule: ScheduleRow[] = []
  let totalInterest = 0
  for (let month = 1; month <= tenureMonths; month++) {
    const interest = balance * rate
    if (month <= moratoriumMonths) {
      balance += interest
      totalInterest += interest
      schedule.push({ month, payment: 0, principal: 0, interest: round(interest), balance: round(balance), moratorium: true })
    } else {
      const payment = month === tenureMonths ? balance + interest : emi
      const principalPaid = Math.min(balance, payment - interest)
      balance = Math.max(0, balance - principalPaid)
      totalInterest += interest
      schedule.push({ month, payment: round(payment), principal: round(principalPaid), interest: round(interest), balance: round(balance), moratorium: false })
    }
  }
  const ratio = monthlyIncome ? emi / monthlyIncome : undefined
  return { principal, annualRate, tenureMonths, moratoriumMonths, emi: round(emi), totalInterest: round(totalInterest), totalPayable: round(principal + totalInterest), schedule, affordability: { status: ratio === undefined ? 'WATCH' : ratio < 0.3 ? 'COMFORTABLE' : ratio <= 0.5 ? 'WATCH' : 'HIGH', ratio } }
}
