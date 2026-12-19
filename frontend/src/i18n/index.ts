import i18n from 'i18next'
import { initReactI18next } from 'react-i18next'
import en from './en.json'
import hi from './hi.json'
import kn from './kn.json'
import type { Language } from '../types'

export const languageMeta: Record<Language, { label: string; locale: string; font: string }> = {
  en: { label: 'EN', locale: 'en-IN', font: 'Noto Sans' },
  hi: { label: 'हिन्दी', locale: 'hi-IN', font: 'Noto Sans Devanagari' },
  kn: { label: 'ಕನ್ನಡ', locale: 'kn-IN', font: 'Noto Sans Kannada' },
}

const stored = (localStorage.getItem('sahaj-language') as Language | null) || 'en'
i18n.use(initReactI18next).init({ resources: { en: { translation: en }, hi: { translation: hi }, kn: { translation: kn } }, lng: stored, fallbackLng: 'en', interpolation: { escapeValue: false } })

export function setLanguage(language: Language) {
  localStorage.setItem('sahaj-language', language)
  document.documentElement.lang = languageMeta[language].locale
  document.documentElement.style.setProperty('--font-app', `'${languageMeta[language].font}', 'Noto Sans', sans-serif`)
  void i18n.changeLanguage(language)
}
setLanguage(stored)
export default i18n
