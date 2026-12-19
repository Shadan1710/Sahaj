export function calculateBreakEvenMonths(projectCost: number, monthlyMarginContribution: number): number {
  if (projectCost <= 0 || monthlyMarginContribution <= 0) return 0
  return Math.ceil(projectCost / monthlyMarginContribution)
}

export function cumulativeProfit(projectCost: number, monthlyMarginContribution: number, months = 24) {
  return Array.from({ length: months }, (_, index) => ({ month: index + 1, profit: Math.round(monthlyMarginContribution * (index + 1) - projectCost) }))
}
