import { useEffect, useState } from 'react'
import { errorText } from '../services/api'

/** Load data when `key` changes, ignoring answers that arrive for an older key. */
export function useLoad<T>(key: string, load: () => Promise<T>): { data: T | null; error: string } {
  const [state, setState] = useState<{ key: string; data: T | null; error: string }>({ key: '', data: null, error: '' })
  useEffect(() => {
    let current = true
    load()
      .then((data) => { if (current) setState({ key, data, error: '' }) })
      .catch((cause) => { if (current) setState({ key, data: null, error: errorText(cause) }) })
    return () => { current = false }
    // `key` stands for everything `load` reads.
    // oxlint-disable-next-line react-hooks/exhaustive-deps
  }, [key])
  return state.key === key ? { data: state.data, error: state.error } : { data: null, error: '' }
}
