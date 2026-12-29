import { ChevronLeft, ChevronRight, Mic, Square } from 'lucide-react'
import { useCallback, useEffect, useRef, useState } from 'react'
import { useLearner } from '../hooks/learnerContext'
import { useAudioRecorder } from '../hooks/useAudioRecorder'
import { useSpeaker } from '../hooks/useSpeaker'
import { api, errorText } from '../services/api'
import type { Phrase, SpeakingResult } from '../types'
import { ListenButtons, PhraseLines } from './PhraseLines'

type Props = {
  phrases: Phrase[]
  phraseId: string
  onChange: (id: string) => void
  onResult?: (phrase: Phrase, result: SpeakingResult) => void
}

export function SpeakingPractice({ phrases, phraseId, onChange, onResult }: Props) {
  const { learner, target } = useLearner()
  const speaker = useSpeaker(target.code)
  const [result, setResult] = useState<SpeakingResult | null>(null)
  const [clipUrl, setClipUrl] = useState('')
  const [checking, setChecking] = useState(false)
  const [error, setError] = useState('')
  const attempt = useRef(0)

  const index = Math.max(0, phrases.findIndex((phrase) => phrase.id === phraseId))
  const phrase = phrases[index]

  useEffect(() => () => { if (clipUrl) URL.revokeObjectURL(clipUrl) }, [clipUrl])

  function open(id: string) {
    attempt.current += 1
    speaker.stop()
    setResult(null)
    setClipUrl('')
    setChecking(false)
    setError('')
    onChange(id)
  }

  const recorder = useAudioRecorder(useCallback(async (clip: Blob) => {
    const current = ++attempt.current
    setClipUrl(URL.createObjectURL(clip))
    setError('')
    setResult(null)
    setChecking(true)
    try {
      const { transcript } = await api.transcribe(clip, target.code)
      if (current !== attempt.current) return
      if (!transcript.trim()) {
        setError('No speech was heard. Move closer to the microphone and try again.')
        return
      }
      const checked = await api.checkSpeaking({ learner_id: learner.id, target: phrase.text, transcript, phrase_id: phrase.id })
      if (current !== attempt.current) return
      setResult(checked)
      onResult?.(phrase, checked)
    } catch (cause) {
      if (current === attempt.current) setError(errorText(cause))
    } finally {
      if (current === attempt.current) setChecking(false)
    }
  }, [learner.id, onResult, phrase, target.code]))

  function toggleRecording() {
    if (recorder.recording) recorder.stop()
    else {
      speaker.stop()
      void recorder.start()
    }
  }

  const problem = error || recorder.error || speaker.error
  return (
    <>
        <div className="practice-layout">
          <section className="card practice-target">
            <PhraseLines phrase={phrase} lang={target.code} />
            <ListenButtons text={phrase.text} {...speaker} />
            <div className="pager">
              <button type="button" className="btn btn-secondary" disabled={index === 0 || recorder.recording} onClick={() => open(phrases[index - 1].id)}><ChevronLeft size={15} /> Previous</button>
              <span className="muted">{index + 1} of {phrases.length}</span>
              <button type="button" className="btn btn-secondary" disabled={index === phrases.length - 1 || recorder.recording} onClick={() => open(phrases[index + 1].id)}>Next <ChevronRight size={15} /></button>
            </div>
          </section>
          <section className="card practice-record">
            <button type="button" className={`record-button${recorder.recording ? ' recording' : ''}`} onClick={toggleRecording} disabled={checking}>
              {recorder.recording ? <Square /> : <Mic />}<span>{recorder.recording ? 'Stop' : checking ? 'Checking…' : result ? 'Try again' : 'Record'}</span>
            </button>
            {clipUrl && <audio controls src={clipUrl} aria-label="Your recording" />}
          </section>
        </div>
      {problem && <p className="error-text" role="alert">{problem}</p>}
      {result && (
        <section className="card analysis-card" aria-live="polite">
          <h2 className={result.passed ? 'feedback-good' : 'feedback-warn'}>{result.score === 100 ? 'Every word was understood' : result.passed ? 'Understood, with small differences' : 'Not quite. Listen again and retry'}</h2>
          <p className="word-row" lang={target.code}>{result.words.map((word, position) => <span key={position} className={`word-chip ${word.matched ? 'good' : 'bad'}`}>{word.text}</span>)}</p>
          <p><strong>Heard:</strong> <span lang={target.code}>{result.transcript}</span></p>
          {result.extra_words.length > 0 && <p><strong>Not in the phrase:</strong> <span lang={target.code}>{result.extra_words.join(', ')}</span></p>}
          <p className="sample-note">{result.score}% match between what speech recognition heard and the phrase. It checks words, not accent.</p>
        </section>
      )}
    </>
  )
}
