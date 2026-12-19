import { useCallback, useState } from 'react'
export function useToast() { const [message, setMessage] = useState(''); const show = useCallback((next: string) => { setMessage(next); window.setTimeout(() => setMessage(''), 2600) }, []); return { message, show } }
