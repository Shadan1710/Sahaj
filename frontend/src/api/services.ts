import { apiFetch, usingMocks } from './client'
import { buildMockAnalysis, categories, mockDelay } from './mocks'
import type { AnalysisInput, AnalysisResult, FinancePlan } from '../types'
import { calculateFinance, classifyLoan } from '../lib/finance'

export async function getCategories() { return usingMocks ? mockDelay(categories, 250) : apiFetch<typeof categories>('/api/categories') }
export async function classifyMargin(marginCapital: number): Promise<ReturnType<typeof classifyLoan>> { return usingMocks ? mockDelay(classifyLoan(marginCapital), 180) : apiFetch<ReturnType<typeof classifyLoan>>('/api/finance/classify', { method: 'POST', body: JSON.stringify({ marginCapital }) }) }
export async function calculatePlan(values: { principal: number; annualRate: number; tenureMonths: number; moratoriumMonths: number; monthlyIncome?: number }): Promise<FinancePlan> { return usingMocks ? mockDelay(calculateFinance(values.principal, values.annualRate, values.tenureMonths, values.moratoriumMonths, values.monthlyIncome), 160) : apiFetch<FinancePlan>('/api/finance/calculate', { method: 'POST', body: JSON.stringify(values) }) }
export async function createAnalysis(input: AnalysisInput): Promise<AnalysisResult> { return usingMocks ? mockDelay(buildMockAnalysis(input), 800) : apiFetch<AnalysisResult>('/api/analyses', { method: 'POST', body: JSON.stringify(input) }) }
export async function getAnalysis(id: string): Promise<AnalysisResult> { return usingMocks ? mockDelay(JSON.parse(localStorage.getItem(`analysis:${id}`) || JSON.stringify(buildMockAnalysis({ state: 'Karnataka', district: 'Bengaluru Rural', village: 'Devanahalli', lat: 13.2443, lng: 77.7114, marginCapital: 50000, categoryId: 'grocery', language: 'en' }))), 200) : apiFetch<AnalysisResult>(`/api/analyses/${id}`) }
export async function saveAnalysis(analysis: AnalysisResult) { localStorage.setItem(`analysis:${analysis.id}`, JSON.stringify(analysis)); const existing = JSON.parse(localStorage.getItem('saved-reports') || '[]'); if (!existing.some((item: AnalysisResult) => item.id === analysis.id)) localStorage.setItem('saved-reports', JSON.stringify([analysis, ...existing])); return analysis }
export async function getSavedReports(): Promise<AnalysisResult[]> { return usingMocks ? mockDelay(JSON.parse(localStorage.getItem('saved-reports') || '[]'), 250) : apiFetch('/api/reports') }
