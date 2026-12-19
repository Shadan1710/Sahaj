import type { Language } from '../types'

export function money(value: number, language: Language = 'en') {
  return new Intl.NumberFormat(language === 'en' ? 'en-IN' : language === 'hi' ? 'hi-IN' : 'kn-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(value)
}
export function compactMoney(value: number) { return `₹${Math.round(value / 1000)}k` }
export function labelForLoan(type: string) { return type === 'MICRO_FINANCE' ? 'Micro Finance' : type === 'TERM_LOAN' ? 'Term Loan' : 'Out of scheme range' }
