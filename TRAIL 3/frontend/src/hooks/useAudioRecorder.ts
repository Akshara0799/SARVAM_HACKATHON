import { useRef, useState } from 'react'

export function useAudioRecorder() {
  const recorder = useRef<MediaRecorder | null>(null)
  const chunks = useRef<Blob[]>([])
  const finished = useRef<Promise<Blob> | null>(null)
  const [recording, setRecording] = useState(false)
  const [blob, setBlob] = useState<Blob | null>(null)
  const [url, setUrl] = useState('')

  async function start(): Promise<void> {
    if (!navigator.mediaDevices?.getUserMedia) throw new Error('Microphone recording is not supported in this browser.')
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
    finished.current = new Promise((resolve, reject) => {
      try {
        const instance = new MediaRecorder(stream)
        recorder.current = instance
        chunks.current = []
        instance.ondataavailable = (event) => {
          if (event.data.size > 0) chunks.current.push(event.data)
        }
        instance.onerror = () => {
          stream.getTracks().forEach((track) => track.stop())
          setRecording(false)
          reject(new Error('The microphone recording failed. Please try again.'))
        }
        instance.onstop = () => {
          stream.getTracks().forEach((track) => track.stop())
          setRecording(false)
          resolve(new Blob(chunks.current, { type: instance.mimeType || 'audio/webm' }))
        }
        instance.start()
        setRecording(true)
      } catch (error) {
        stream.getTracks().forEach((track) => track.stop())
        reject(error instanceof Error ? error : new Error('Unable to start microphone recording.'))
      }
    })
  }

  async function stop(): Promise<Blob> {
    if (recorder.current?.state !== 'recording' || !finished.current) throw new Error('There is no active recording.')
    recorder.current.stop()
    const result = await finished.current
    setBlob(result)
    setUrl(URL.createObjectURL(result))
    return result
  }

  function clear() {
    if (url) URL.revokeObjectURL(url)
    setBlob(null)
    setUrl('')
  }

  return { recording, blob, url, start, stop, clear }
}
