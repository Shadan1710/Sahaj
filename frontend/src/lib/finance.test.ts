import { describe, expect, it } from 'vitest'
import { calculateFinance, classifyLoan } from './finance'

describe('finance helpers', () => {
  it('classifies scheme boundaries', () => {
    expect(classifyLoan(15555.55).loanType).toBe('MICRO_FINANCE')
    expect(classifyLoan(15555.56).loanType).toBe('TERM_LOAN')
  })
  it('matches the known zero-rate fixture', () => {
    const plan = calculateFinance(120000, 0, 12, 0)
    expect(plan.emi).toBe(10000)
    expect(plan.schedule[plan.schedule.length - 1]?.balance).toBe(0)
  })
})
