export type BrowserRecognition = {
  lang: string
  interimResults: boolean
  continuous: boolean
  onresult: ((event: { results: ArrayLike<ArrayLike<{ transcript: string }>> }) => void) | null
  onerror: ((event: { error?: string }) => void) | null
  onend: (() => void) | null
  start: () => void
  stop: () => void
}

type RecognitionConstructor = new () => BrowserRecognition

export function getSpeechRecognition(): RecognitionConstructor | null {
  const browserWindow = window as unknown as { SpeechRecognition?: RecognitionConstructor; webkitSpeechRecognition?: RecognitionConstructor }
  return browserWindow.SpeechRecognition || browserWindow.webkitSpeechRecognition || null
}

export function startBrowserRecognition(language: string, onText: (text: string) => void, onError: (message: string) => void, onEnd: () => void) {
  const Recognition = getSpeechRecognition()
  if (!Recognition) { onError('unsupported'); return null }
  const recognition = new Recognition()
  recognition.lang = language
  recognition.interimResults = false
  recognition.continuous = false
  recognition.onresult = (event) => {
    const transcript = Array.from(event.results).map((result) => result[0]?.transcript || '').join(' ').trim()
    if (transcript) onText(transcript)
  }
  recognition.onerror = (event) => onError(event.error || 'recognition-error')
  recognition.onend = onEnd
  try { recognition.start() } catch { onError('microphone-busy') }
  return recognition
}
