import { useState } from 'react'
import { Link, NavLink, Route, Routes, useLocation, useNavigate } from 'react-router-dom'
import { BookOpen, ChevronRight, CircleHelp, Home, Languages, Mic, NotebookPen, Sparkles } from 'lucide-react'
import { useTranslation } from 'react-i18next'
import i18n, { languageMeta, setLanguage } from './i18n'
import type { Language } from './types'
import { startBrowserRecognition } from './lib/voice'
import LandingPage from './pages/LandingPage'
import AnalysePage from './pages/AnalysePage'
import ResultsPage from './pages/ResultsPage'
import FinancePage from './pages/FinancePage'
import ReportPage from './pages/ReportPage'
import ComparePage from './pages/ComparePage'
import ReportsPage from './pages/ReportsPage'
import AuthPage from './pages/AuthPage'
import AboutPage from './pages/AboutPage'

function Header() {
  const { t } = useTranslation(); const location = useLocation()
  const links = [{ to: '/', label: t('nav.home') }, { to: '/analyse', label: t('nav.analyse') }, { to: '/reports', label: t('nav.reports') }, { to: '/about', label: t('nav.about') }]
  return <header className="topbar"><div className="container topbar-inner"><Link to="/" className="brand"><img src="/logo.svg" alt="" /><span>{t('brand')}<small>{t('tagline')}</small></span></Link><nav className="nav-links" aria-label="Primary navigation">{links.map((link) => <NavLink key={link.to} to={link.to} className={({ isActive }) => `nav-link ${isActive || (link.to === '/' && location.pathname === '/') ? 'active' : ''}`}>{link.label}</NavLink>)}</nav><div className="lang-switch" aria-label="Language"><Languages size={16} color="var(--forest)" />{(['en', 'hi', 'kn'] as Language[]).map((lang) => <button key={lang} className={`lang-btn ${i18n.language === lang ? 'active' : ''}`} onClick={() => setLanguage(lang)}>{languageMeta[lang].label}</button>)}</div></div></header>
}
function BottomNav() { const { t } = useTranslation(); return <nav className="bottom-nav" aria-label="Mobile navigation"><NavLink to="/" className="bottom-link"><Home size={19} />{t('nav.home')}</NavLink><NavLink to="/analyse" className="bottom-link"><Sparkles size={19} />{t('nav.analyse')}</NavLink><NavLink to="/reports" className="bottom-link"><BookOpen size={19} />{t('nav.reports')}</NavLink><NavLink to="/about" className="bottom-link"><CircleHelp size={19} />{t('nav.about')}</NavLink></nav> }
function VoiceFab() { const { t, i18n } = useTranslation(); const [listening, setListening] = useState(false); const [transcript, setTranscript] = useState(''); const [error, setError] = useState('')
  const speak = () => { if (listening) return; setError(''); setTranscript(''); setListening(true); startBrowserRecognition(languageMeta[(i18n.language as Language) || 'en'].locale, (text) => setTranscript(text), (reason) => { setListening(false); setError(reason === 'unsupported' ? t('common.voiceUnsupported') : 'Please allow microphone access and try again.') }, () => setListening(false)) }
  return <><button className={`voice-fab ${listening ? 'listening' : ''}`} onClick={speak} aria-label={t('wizard.voice')} title={t('wizard.voice')}><Mic size={24} /><small>{listening ? 'Listening…' : t('common.beta')}</small></button>{(transcript || error) && <div className="voice-feedback" role="status">{transcript || error}</div>}</>
}
function Footer() { const { t } = useTranslation(); return <footer className="footer"><div className="container footer-row"><span>© 2026 {t('brand')}</span><span>{t('landing.trust')}</span></div></footer> }
function App() { return <><Header /><main className="page-shell"><Routes><Route path="/" element={<LandingPage />} /><Route path="/auth" element={<AuthPage />} /><Route path="/analyse" element={<AnalysePage />} /><Route path="/results/:id" element={<ResultsPage />} /><Route path="/results/:id/finance" element={<FinancePage />} /><Route path="/results/:id/report" element={<ReportPage />} /><Route path="/compare" element={<ComparePage />} /><Route path="/reports" element={<ReportsPage />} /><Route path="/about" element={<AboutPage />} /><Route path="*" element={<NotFound />} /></Routes><Footer /></main><VoiceFab /><BottomNav /></> }
function NotFound() { const { t } = useTranslation(); return <section className="section"><div className="container empty"><NotebookPen size={40} color="var(--forest)" /><h2>{t('common.notFound')}</h2><Link className="btn btn-primary" to="/">{t('common.backHome')}<ChevronRight size={18} /></Link></div></section> }
export default App
