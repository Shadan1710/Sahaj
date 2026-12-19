export type Language = 'en' | 'hi' | 'kn'
export type LoanType = 'MICRO_FINANCE' | 'TERM_LOAN' | 'OUT_OF_RANGE'
export type Verdict = 'FEASIBLE' | 'RISKY' | 'NOT_RECOMMENDED'

export interface Category {
  id: string
  key: string
  name: Record<Language, string>
  icon: string
  startupCost: string
  margin: number
  price: number
}

export interface Competitor {
  id: string
  name: string
  distance: number
  lat: number
  lng: number
  type: string
  address?: string
  source?: string
}

export interface FinancePlan {
  principal: number; annualRate: number; tenureMonths: number; moratoriumMonths: number
  emi: number; totalInterest: number; totalPayable: number; schedule: ScheduleRow[]
  affordability: { status: 'COMFORTABLE' | 'WATCH' | 'HIGH'; ratio?: number }
}
export interface ScheduleRow { month: number; payment: number; principal: number; interest: number; balance: number; moratorium: boolean }
export interface AnalysisResult {
  id: string; location: { state: string; district: string; village: string; lat: number; lng: number }
  category: Category; projectCost: number; loanAmount: number; loanType: LoanType
  feasibility: { score: number; verdict: Verdict; factors: { label: string; score: number; tone: string }[]; reasons: string[] }
  market: { competitors: Competitor[]; level: 'LOW' | 'MEDIUM' | 'HIGH' | 'LIMITED'; demandIndex: number; dataQuality: 'GOOD' | 'LIMITED' | 'UNAVAILABLE'; radiusKm: number; source?: string; message?: string }
  pricing: { low: number; high: number; localAverage: number; marginPercent: number; breakEvenMonths: number; cumulative: { month: number; profit: number }[] }
  swot: { strengths: string[]; weaknesses: string[]; opportunities: string[]; threats: string[]; source: 'AI' | 'TEMPLATE' }
  finance: FinancePlan
  createdAt: string
}

export interface AnalysisInput { state: string; district: string; village: string; lat: number; lng: number; marginCapital: number; categoryId: string; language: Language }
export interface MarketResult { competitors: Competitor[]; source: string; dataQuality: 'GOOD' | 'LIMITED' | 'UNAVAILABLE'; radiusKm: number; message?: string; error?: string; providerEndpoint?: string }
export interface LocationResult { displayName: string; lat: number; lng: number; state: string; district: string; village: string; source: string; postalName?: string }
