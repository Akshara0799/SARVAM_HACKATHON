import { useCallback, useEffect, useRef, useState } from 'react'
import { api, errorText } from '../services/api'
import { useStudentContext } from './studentContext'

const synth = typeof window !== 'undefined' && 'speechSynthesis' in window ? window.speechSynthesis : null

/**
 * Reads English aloud in a chosen accent. Indian English uses Sarvam when the server has a key. Other
 * accents use the voices of the browser and device, because Sarvam's English voices are Indian English.
 */
export function useAccentVoice() {
  const { live } = useStudentContext()
  const [voices, setVoices] = useState<SpeechSynthesisVoice[]>(() => synth?.getVoices() ?? [])
  const [playing, setPlaying] = useState('')
  const [error, setError] = useState('')
  const audio = useRef<HTMLAudioElement | null>(null)
  const latest = useRef(0)

  useEffect(() => {
    if (!synth) return
    // Browsers load their voices a moment after the page.
    const update = () => setVoices(synth.getVoices())
    update()
    synth.addEventListener('voiceschanged', update)
    return () => synth.removeEventListener('voiceschanged', update)
  }, [])

  const voiceFor = useCallback((locale: string) => {
    const matches = voices.filter((voice) => voice.lang.replace('_', '-').toLowerCase() === locale.toLowerCase())
    return matches.find((voice) => /natural|google|premium|enhanced/i.test(voice.name)) ?? matches[0]
  }, [voices])

  const canSpeak = useCallback((locale: string) =>
    (locale === 'en-IN' && live === true) || Boolean(voiceFor(locale)), [live, voiceFor])

  const stop = useCallback(() => {
    latest.current += 1
    synth?.cancel()
    audio.current?.pause()
    audio.current = null
    setPlaying('')
  }, [])

  /** `key` names what is playing, so a page can show which button is active. */
  const speak = useCallback(async (text: string, locale = 'en-IN', pace = 1, key = text) => {
    stop()
    const ticket = latest.current
    setError('')
    setPlaying(key)
    if (locale === 'en-IN' && live) {
      try {
        const clip = await api.synthesize(text, pace)
        if (ticket !== latest.current) return
        const player = new Audio(`data:${clip.mime_type};base64,${clip.audio_base64}`)
        audio.current = player
        player.onended = () => { if (ticket === latest.current) setPlaying('') }
        await player.play()
      } catch (cause) {
        if (ticket !== latest.current) return
        setPlaying('')
        setError(errorText(cause))
      }
      return
    }
    const voice = voiceFor(locale)
    if (!synth || !voice) {
      setPlaying('')
      setError('This device has no voice for this accent.')
      return
    }
    // One sentence at a time, because some browsers cut off long passages.
    const parts = text.match(/[^.!?]+[.!?]*/g) ?? [text]
    parts.forEach((part, index) => {
      const line = new SpeechSynthesisUtterance(part.trim())
      line.voice = voice
      line.lang = voice.lang
      line.rate = pace
      if (index === parts.length - 1) line.onend = () => { if (ticket === latest.current) setPlaying('') }
      line.onerror = (event) => {
        if (ticket !== latest.current || event.error === 'canceled' || event.error === 'interrupted') return
        setPlaying('')
        setError('The voice could not be played. Please try again.')
      }
      synth.speak(line)
    })
  }, [live, stop, voiceFor])

  useEffect(() => stop, [stop])

  return { speak, stop, canSpeak, playing, error }
}
