import { ArrowRight } from 'lucide-react'
import { Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import type { AnalysisResult } from '../../types'
import { money, labelForLoan } from '../../lib/format'
import Card from '../ui/Card'
import DataBadge from '../ui/DataBadge'
export default function SummaryStrip({ result }: { result: AnalysisResult }) { const { t, i18n } = useTranslation(); const lang = i18n.language as 'en'|'hi'|'kn'; return <div className="summary-strip"><div className="metric"><div className="label">{t('results.score')}</div><div className="value">{result.feasibility.score}/100</div><span className="badge green">{result.feasibility.verdict}</span></div><div className="metric"><div className="label">{t('results.emi')} · <DataBadge /></div><div className="value">{money(result.finance.emi, lang)}</div></div><div className="metric"><div className="label">{t('wizard.loan')} · <DataBadge /></div><div className="value">{money(result.loanAmount, lang)}</div><span className="badge">{labelForLoan(result.loanType)}</span></div><Card className="soft" style={{ padding: 15 } as never}><div className="label">{t('results.breakEven')}</div><div className="value">{result.pricing.breakEvenMonths} {t('results.months')}</div><Link to={`/results/${result.id}/finance`} style={{ color: 'var(--forest)', fontSize: '.78rem', fontWeight: 800, display: 'inline-flex', gap: 4, alignItems: 'center', marginTop: 6 }}>{t('results.viewPlanner')}<ArrowRight size={13} /></Link></Card></div> }
