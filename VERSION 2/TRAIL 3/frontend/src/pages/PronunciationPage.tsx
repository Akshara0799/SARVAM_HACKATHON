import { ArrowRight, Mic, Square, Volume2 } from 'lucide-react'
import { useCallback, useEffect, useState } from 'react'
import { accents, sentences } from '../content'
import { useStudent, useStudentContext } from '../hooks/studentContext'
import { useAccentVoice } from '../hooks/useAccentVoice'
import { useAudioRecorder } from '../hooks/useAudioRecorder'
import { api, errorText } from '../services/api'
import type { SpeakingResult } from '../types'

const groups = [...new Set(sentences.map((sentence) => sentence.group))]

function paceNote(wordsPerMinute: number) {
  if (wordsPerMinute < 90) return 'slower than most conversation'
  if (wordsPerMinute > 180) return 'faster than most conversation'
  return 'a comfortable conversation speed'
}

export function PronunciationPage() {
  const student = useStudent()
  const { live } = useStudentContext()
  const { speak, stop, canSpeak, error: voiceError } = useAccentVoice()
  const [index, setIndex] = useState(0)
  const [locale, setLocale] = useState('en-IN')
  const [clipUrl, setClipUrl] = useState('')
  const [result, setResult] = useState<SpeakingResult | null>(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const target = sentences[index]

  useEffect(() => () => { if (clipUrl) URL.revokeObjectURL(clipUrl) }, [clipUrl])

  const recorder = useAudioRecorder(useCallback(async (clip: Blob, seconds: number) => {
    setClipUrl(URL.createObjectURL(clip))
    setBusy(true)
    setError('')
    try {
      const { transcript } = await api.transcribe(clip)
      if (!transcript.trim()) throw new Error('No speech was heard. Move closer to the microphone and try again.')
      setResult(await api.analyzeSpeech({ user_id: student.id, target: target.text, transcript, ref: target.id, seconds }))
    } catch (cause) {
      setError(errorText(cause))
    } finally {
      setBusy(false)
    }
  }, [student.id, target]))

  function choose(next: number) {
    stop()
    setIndex(next)
    setResult(null)
    setClipUrl('')
    setError('')
  }

  function toggleRecording() {
    if (recorder.recording) recorder.stop()
    else {
      stop()
      setResult(null)
      setClipUrl('')
      void recorder.start()
    }
  }

  const locked = busy || recorder.recording
  const problem = error || recorder.error || voiceError
  return (
    <div className="page-content">
      <div className="page-heading">
        <div><h1>Repeat and review</h1><p>Listen, say the sentence, and see which words were understood.</p></div>
        <select className="select-small" aria-label="Sentence" value={index} disabled={locked} onChange={(event) => choose(Number(event.target.value))}>
          {groups.map((group) => <optgroup key={group} label={group}>{sentences.map((item, position) => item.group === group && <option key={item.id} value={position}>{item.text}</option>)}</optgroup>)}
        </select>
      </div>
      <div className="practice-layout">
        <section className="card practice-target">
          <p className="muted">{target.group}</p>
          <h2 className="target-words">{result ? result.words.map((word, position) => <span key={position} className={word.matched ? 'word-ok' : 'word-missed'}>{word.text} </span>) : target.text}</h2>
          <div className="heading-tools">
            <select className="select-small" aria-label="Accent to listen to" value={locale} onChange={(event) => setLocale(event.target.value)}>
              {accents.map((accent) => <option key={accent.locale} value={accent.locale} disabled={!canSpeak(accent.locale)}>{accent.name}{canSpeak(accent.locale) ? '' : ' (no voice here)'}</option>)}
            </select>
            <button type="button" className="btn btn-secondary btn-small" disabled={!canSpeak(locale) || recorder.recording} onClick={() => void speak(target.text, locale)}><Volume2 size={15} /> Listen</button>
            <button type="button" className="btn btn-secondary btn-small" disabled={!canSpeak(locale) || recorder.recording} onClick={() => void speak(target.text, locale, 0.7)}>Slowly</button>
          </div>
        </section>
        <section className="card practice-record">
          <h3>Your turn</h3>
          <button type="button" className={`record-button ${recorder.recording ? 'recording' : ''}`} disabled={busy || live === false} onClick={toggleRecording}>{recorder.recording ? <Square /> : <Mic />}<span>{recorder.recording ? 'Stop' : busy ? 'Checking…' : 'Record'}</span></button>
          {live === false && <p className="muted">Recording needs a Sarvam key on the server.</p>}
          {clipUrl && <audio controls src={clipUrl} aria-label="Your recording" />}
        </section>
      </div>
      {problem && <p className="error-text" role="alert">{problem}</p>}
      {result && (
        <section className="card analysis-card" aria-live="polite">
          <h3 className={result.passed ? 'feedback-good' : 'feedback-warn'}>{result.score}% of the sentence was understood</h3>
          <p>Heard: {result.transcript}</p>
          {result.words.some((word) => !word.matched) && <p className="feedback-bad">Try again: {result.words.filter((word) => !word.matched).map((word) => word.text).join(', ')}</p>}
          {result.extra_words.length > 0 && <p className="feedback-warn">Also heard: {result.extra_words.join(', ')}</p>}
          {result.words_per_minute && <p>Speed: about {result.words_per_minute} words a minute, {paceNote(result.words_per_minute)}.</p>}
          <p className="sample-note">This compares the words speech recognition heard. It does not grade your accent or individual sounds.</p>
        </section>
      )}
      <button type="button" className="text-button" disabled={locked} onClick={() => choose((index + 1) % sentences.length)}>Next sentence <ArrowRight size={15} /></button>
    </div>
  )
}
