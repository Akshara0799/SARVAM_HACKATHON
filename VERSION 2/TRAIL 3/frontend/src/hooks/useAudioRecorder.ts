import { useCallback, useEffect, useRef, useState } from 'react'

// Sarvam's live transcription accepts clips under 30 seconds.
const MAX_SECONDS = 28

/** Records one clip at a time and hands it to `onClip` when recording stops. */
export function useAudioRecorder(onClip: (clip: Blob, seconds: number) => void) {
  const recorder = useRef<MediaRecorder | null>(null)
  const discard = useRef(false)
  const starting = useRef(false)
  const deliver = useRef(onClip)
  const [recording, setRecording] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => { deliver.current = onClip }, [onClip])

  const start = useCallback(async () => {
    if (starting.current || recorder.current) return
    setError('')
    if (!navigator.mediaDevices?.getUserMedia) {
      setError('This browser cannot record here. Open the app on localhost or over HTTPS in Chrome or Edge.')
      return
    }
    starting.current = true
    discard.current = false
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      const release = () => stream.getTracks().forEach((track) => track.stop())
      if (discard.current) {
        release()
        return
      }
      const instance = new MediaRecorder(stream)
      const chunks: Blob[] = []
      const startedAt = performance.now()
      const timer = window.setTimeout(() => instance.stop(), MAX_SECONDS * 1000)
      instance.ondataavailable = (event) => { if (event.data.size > 0) chunks.push(event.data) }
      instance.onstop = () => {
        window.clearTimeout(timer)
        release()
        recorder.current = null
        if (discard.current) return
        setRecording(false)
        if (chunks.length) deliver.current(new Blob(chunks, { type: instance.mimeType || 'audio/webm' }), (performance.now() - startedAt) / 1000)
        else setError('Nothing was recorded. Please try again.')
      }
      recorder.current = instance
      instance.start()
      setRecording(true)
    } catch (cause) {
      const name = cause instanceof DOMException ? cause.name : ''
      setError(name === 'NotAllowedError' ? 'Allow microphone access in your browser to record.'
        : name === 'NotFoundError' ? 'No microphone was found.' : 'Recording could not start. Please try again.')
    } finally {
      starting.current = false
    }
  }, [])

  const stop = useCallback(() => {
    if (recorder.current?.state === 'recording') recorder.current.stop()
  }, [])

  // Leaving the page turns the microphone off and drops the clip.
  useEffect(() => {
    discard.current = false
    return () => {
      discard.current = true
      if (recorder.current?.state === 'recording') recorder.current.stop()
    }
  }, [])

  return { recording, error, start, stop }
}
