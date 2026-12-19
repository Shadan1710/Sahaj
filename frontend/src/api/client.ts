const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'
const USE_MOCKS = import.meta.env.VITE_USE_MOCKS !== 'false'

export async function apiFetch<T>(path: string, options: RequestInit = {}): Promise<T> {
  const controller = new AbortController()
  const timeout = window.setTimeout(() => controller.abort(), 12000)
  const token = localStorage.getItem('sahaj-token')
  try {
    const response = await fetch(`${API_URL}${path}`, { ...options, signal: controller.signal, headers: { 'Content-Type': 'application/json', ...(token ? { Authorization: `Bearer ${token}` } : {}), ...(options.headers || {}) } })
    const body = await response.json()
    if (!response.ok) throw new Error(body?.error?.message || 'Request failed')
    return body
  } finally { window.clearTimeout(timeout) }
}
export const usingMocks = USE_MOCKS
