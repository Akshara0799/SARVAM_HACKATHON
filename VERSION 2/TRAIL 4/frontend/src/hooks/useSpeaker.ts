import { useCallback, useEffect, useRef, useState } from 'react'
import { api, errorText } from '../services/api'

export const SLOW_PACE = 0.7

/** Reads text aloud, one clip at a time. `loadingText` is the text being fetched. */
export function useSpeaker(languageCode: string) {
  const audio = useRef<HTMLAudioElement | null>(null)
  const latest = useRef(0)
  const [loadingText, setLoadingText] = useState('')
  const [error, setError] = useState('')

  const stop = useCallback(() => {
    latest.current += 1
    audio.current?.pause()
    audio.current = null
    setLoadingText('')
  }, [])

  const speak = useCallback(async (text: string, pace = 1) => {
    stop()
    const ticket = latest.current
    setError('')
    setLoadingText(text)
    try {
      const clip = await api.synthesize(text, languageCode, pace)
      if (ticket !== latest.current) return
      audio.current = new Audio(`data:${clip.mime_type};base64,${clip.audio_base64}`)
      await audio.current.play()
    } catch (cause) {
      // Pausing a clip that is still starting rejects play(); that is not a failure.
      if (ticket === latest.current) setError(errorText(cause))
    } finally {
      if (ticket === latest.current) setLoadingText('')
    }
  }, [languageCode, stop])

  useEffect(() => stop, [stop])

  return { speak, stop, loadingText, error }
}
