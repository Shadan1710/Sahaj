import type { AnalysisInput, AnalysisResult, Category, Language } from '../types'
import { calculateFinance, classifyLoan } from '../lib/finance'
import { calculateBreakEvenMonths, cumulativeProfit } from '../lib/breakEven'

export const categories: Category[] = [
  { id: 'grocery', key: 'grocery', name: { en: 'Grocery shop', hi: 'किराना दुकान', kn: 'ಕಿರಾಣಿ ಅಂಗಡಿ' }, icon: '🧺', startupCost: '₹1.5L–₹8L', margin: 22, price: 80 },
  { id: 'tailoring', key: 'tailoring', name: { en: 'Tailoring unit', hi: 'सिलाई केंद्र', kn: 'ಹೊಲಿಗೆ ಘಟಕ' }, icon: '🧵', startupCost: '₹80k–₹4L', margin: 48, price: 350 },
  { id: 'dairy', key: 'dairy', name: { en: 'Dairy & milk', hi: 'डेयरी और दूध', kn: 'ಹಾಲು ಮತ್ತು ಡೈರಿ' }, icon: '🥛', startupCost: '₹2L–₹10L', margin: 28, price: 60 },
  { id: 'poultry', key: 'poultry', name: { en: 'Poultry unit', hi: 'पोल्ट्री इकाई', kn: 'ಕೋಳಿ ಘಟಕ' }, icon: '🐔', startupCost: '₹2L–₹12L', margin: 24, price: 180 },
  { id: 'tea', key: 'tea', name: { en: 'Tea stall', hi: 'चाय की दुकान', kn: 'ಚಹಾ ಅಂಗಡಿ' }, icon: '🍵', startupCost: '₹60k–₹3L', margin: 55, price: 25 },
  { id: 'vegetable', key: 'vegetable', name: { en: 'Vegetable vendor', hi: 'सब्ज़ी विक्रेता', kn: 'ತರಕಾರಿ ವ್ಯಾಪಾರಿ' }, icon: '🥬', startupCost: '₹40k–₹2L', margin: 32, price: 50 },
  { id: 'repair', key: 'repair', name: { en: 'Repair shop', hi: 'मरम्मत की दुकान', kn: 'ದುರಸ್ತಿ ಅಂಗಡಿ' }, icon: '🔧', startupCost: '₹1L–₹5L', margin: 44, price: 250 },
  { id: 'stall', key: 'stall', name: { en: 'General stall', hi: 'सामान्य स्टॉल', kn: 'ಸಾಮಾನ್ಯ ಸ್ಟಾಲ್' }, icon: '🛍️', startupCost: '₹70k–₹3L', margin: 30, price: 100 },
]

const competitorNames = ['Sri Lakshmi Stores', 'Annapoorna Mart', 'Village Corner Shop', 'Fresh Basket']

export function buildMockAnalysis(input: AnalysisInput): AnalysisResult {
  const category = categories.find((item) => item.id === input.categoryId) || categories[0]
  const { projectCost, loanAmount, loanType } = classifyLoan(input.marginCapital)
  const finance = calculateFinance(loanAmount, 11.5, 60, 3)
  const count = category.id === 'tea' ? 5 : category.id === 'tailoring' ? 2 : 3
  const competitors = Array.from({ length: count }, (_, index) => ({ id: `${category.id}-${index}`, name: competitorNames[index % competitorNames.length], distance: Number((0.45 + index * 0.68).toFixed(2)), lat: input.lat + 0.004 * (index + 1), lng: input.lng - 0.003 * index, type: category.name.en }))
  const demandIndex = category.id === 'tea' || category.id === 'tailoring' ? 76 : 68
  const competitionScore = Math.max(20, 92 - count * 16)
  const capitalScore = input.marginCapital >= (category.id === 'poultry' ? 50000 : 25000) ? 82 : 54
  const repaymentScore = finance.emi / Math.max(1, projectCost / 10) < 0.15 ? 76 : 62
  const score = Math.round(demandIndex * 0.28 + competitionScore * 0.22 + capitalScore * 0.2 + repaymentScore * 0.2 + 72 * 0.1)
  const monthlyMarginContribution = Math.max(3500, Math.round(projectCost * 0.16))
  const breakEvenMonths = calculateBreakEvenMonths(projectCost, monthlyMarginContribution)
  return {
    id: `demo-${Date.now()}`, location: { state: input.state, district: input.district, village: input.village, lat: input.lat, lng: input.lng }, category, projectCost, loanAmount, loanType,
    feasibility: { score, verdict: score >= 70 ? 'FEASIBLE' : score >= 40 ? 'RISKY' : 'NOT_RECOMMENDED', factors: [{ label: 'Demand', score: demandIndex, tone: 'good' }, { label: 'Competition', score: competitionScore, tone: 'good' }, { label: 'Capital fit', score: capitalScore, tone: 'watch' }, { label: 'Repayment', score: repaymentScore, tone: 'good' }, { label: 'Seasonality', score: 72, tone: 'good' }], reasons: ['Local demand looks steady for this category.', 'Your margin can support a cautious launch.', 'Confirm supplier pricing and footfall before borrowing.'] },
    market: { competitors, level: count >= 5 ? 'HIGH' : count >= 3 ? 'MEDIUM' : 'LOW', demandIndex, dataQuality: 'LIMITED', radiusKm: 3 },
    pricing: { low: Math.round(category.price * 0.9), high: Math.round(category.price * 1.15), localAverage: category.price, marginPercent: category.margin, breakEvenMonths, cumulative: cumulativeProfit(projectCost, monthlyMarginContribution, 18) },
    swot: { strengths: ['Clear local need', 'Simple first offer', 'Manageable starting scale'], weaknesses: ['Limited starting buffer', 'Supplier prices can move'], opportunities: ['Repeat customers', 'Add delivery or bundles'], threats: ['Nearby established sellers', 'Seasonal demand changes'], source: 'TEMPLATE' },
    finance, createdAt: new Date().toISOString(),
  }
}

export const sampleInput: AnalysisInput = { state: 'Karnataka', district: 'Bengaluru Rural', village: 'Devanahalli', lat: 13.2443, lng: 77.7114, marginCapital: 50000, categoryId: 'grocery', language: 'en' }
export const sampleAnalysis = buildMockAnalysis(sampleInput)

export async function mockDelay<T>(value: T, ms = 800): Promise<T> { await new Promise((resolve) => setTimeout(resolve, ms)); return value }
