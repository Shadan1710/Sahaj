import { Calculator, TrendingUp } from 'lucide-react'
import { useTranslation } from 'react-i18next'
export default function DataBadge({ kind = 'calculated' }: { kind?: 'calculated' | 'estimate' }) { const { t } = useTranslation(); return <span className="badge"><span aria-hidden>{kind === 'calculated' ? <Calculator size={12} /> : <TrendingUp size={12} />}</span>{t(kind === 'calculated' ? 'common.calculated' : 'common.estimate')}</span> }
