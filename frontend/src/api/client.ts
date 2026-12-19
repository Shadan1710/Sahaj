function previewBackendUrl(): string {
  if (typeof window === 'undefined') return 'http://localhost:8000'
  const host = window.location.hostname
  if (host.endsWith('.manus.computer')) {
    const suffix = host.replace(/^[^-]+-/, '')
    return `${window.location.protocol}//8000-${suffix}`
  }
  return 'http://localhost:8000'
}

const API_URL = import.meta.env.VITE_API_URL || previewBackendUrl()
const USE_MOCKS = import.meta.env.VITE_USE_MOCKS !== 'false'

export async function apiFetch<T>(path: string, options: RequestInit = {}, timeoutMs = 12000): Promise<T> {
  const controller = new AbortController()
  const timeout = window.setTimeout(() => controller.abort(), timeoutMs)
  const externalSignal = options.signal
  const cancelFromCaller = () => controller.abort()
  externalSignal?.addEventListener('abort', cancelFromCaller, { once: true })
  const token = localStorage.getItem('sahaj-token')
  try {
    const response = await fetch(`${API_URL}${path}`, { ...options, signal: controller.signal, headers: { 'Content-Type': 'application/json', ...(token ? { Authorization: `Bearer ${token}` } : {}), ...(options.headers || {}) } })
    const body = await response.json()
    if (!response.ok) throw new Error(body?.error?.message || body?.detail?.message || 'Request failed')
    return body
  } finally { window.clearTimeout(timeout); externalSignal?.removeEventListener('abort', cancelFromCaller) }
}

export async function apiBlob(path: string, options: RequestInit = {}): Promise<Blob> {
  const controller = new AbortController()
  const timeout = window.setTimeout(() => controller.abort(), 30000)
  const token = localStorage.getItem('sahaj-token')
  try {
    const response = await fetch(`${API_URL}${path}`, { ...options, signal: controller.signal, headers: { ...(token ? { Authorization: `Bearer ${token}` } : {}), ...(options.headers || {}) } })
    if (!response.ok) {
      const text = await response.text()
      throw new Error(text || 'Download failed')
    }
    return await response.blob()
  } finally { window.clearTimeout(timeout) }
}

export { API_URL }
export const usingMocks = USE_MOCKS
