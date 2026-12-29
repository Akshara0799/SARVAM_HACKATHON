import { ArrowRight, AudioLines, Check, Eye, Square, Volume2, X } from 'lucide-react'
import { useState } from 'react'
import { accents, listeningExercises } from '../content'
import { useStudent } from '../hooks/studentContext'
import { useAccentVoice } from '../hooks/useAccentVoice'
import { api, errorText } from '../services/api'

export function ListeningLabPage() {
  const student = useStudent()
  const { speak, stop, canSpeak, playing, error: voiceError } = useAccentVoice()
  const [index, setIndex] = useState(0)
  const [chosenLocale, setLocale] = useState('en-GB')
  const [answers, setAnswers] = useState<Record<number, number>>({})
  const [score, setScore] = useState<number | null>(null)
  const [revealed, setRevealed] = useState(false)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const exercise = listeningExercises[index]
  const available = accents.filter((accent) => canSpeak(accent.locale))
  const locale = canSpeak(chosenLocale) ? chosenLocale : available[0]?.locale
  const correct = exercise.questions.filter((item, position) => answers[position] === item.answer).length

  function open(next: number) {
    stop()
    setIndex(next)
    setAnswers({})
    setScore(null)
    setRevealed(false)
    setError('')
  }

  async function check() {
    setSaving(true)
    setError('')
    try {
      setScore((await api.completeListening(student.id, exercise.id, correct, exercise.questions.length)).score)
    } catch (cause) {
      setError(errorText(cause))
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="page-content">
      <div className="page-heading">
        <div><h1>Understand in context</h1><p>Listen first, then answer. Try the same passage in another accent afterwards.</p></div>
        <select className="select-small" aria-label="Exercise" value={index} disabled={saving} onChange={(event) => open(Number(event.target.value))}>
          {listeningExercises.map((item, position) => <option key={item.id} value={position}>{item.title} ({item.level})</option>)}
        </select>
      </div>
      <section className="card listening-card">
        <div className="listening-head"><span className="feature-icon"><AudioLines /></span><div><h2>{exercise.title}</h2><p>{exercise.level}</p></div></div>
        {locale ? (
          <div className="heading-tools">
            <select className="select-small" aria-label="Accent" value={locale} onChange={(event) => { stop(); setLocale(event.target.value) }}>{available.map((accent) => <option key={accent.locale} value={accent.locale}>{accent.name}</option>)}</select>
            <button type="button" className="btn btn-small" onClick={() => playing ? stop() : void speak(exercise.passage, locale)}>{playing ? <><Square size={14} /> Stop</> : <><Volume2 size={15} /> Play</>}</button>
            <button type="button" className="btn btn-secondary btn-small" disabled={Boolean(playing)} onClick={() => void speak(exercise.passage, locale, 0.75)}>Play slowly</button>
          </div>
        ) : <p className="feedback-warn">This browser has no English voice. Try Microsoft Edge, or add a Sarvam key on the server.</p>}
        {exercise.questions.map((item, position) => (
          <fieldset className="listening-question" key={item.question} disabled={score !== null || saving}>
            <legend>{item.question}</legend>
            <div className="answer-grid">{item.options.map((option, choice) => {
              const chosen = answers[position] === choice
              const state = score === null ? '' : choice === item.answer ? ' correct' : chosen ? ' incorrect' : ''
              return <button type="button" key={option} aria-pressed={chosen} className={`answer-option${chosen ? ' selected' : ''}${state}`} onClick={() => setAnswers((current) => ({ ...current, [position]: choice }))}>{state === ' correct' ? <Check size={15} /> : state === ' incorrect' ? <X size={15} /> : null}<span>{option}</span></button>
            })}</div>
          </fieldset>
        ))}
        {(error || voiceError) && <p className="error-text" role="alert">{error || voiceError}</p>}
        <div className="heading-tools">
          {score === null
            ? <button type="button" className="btn" disabled={saving || Object.keys(answers).length < exercise.questions.length} onClick={() => void check()}>Check my answers</button>
            : <><strong role="status" className={score === 100 ? 'feedback-good' : 'feedback-warn'}>{correct} of {exercise.questions.length} correct</strong><button type="button" className="btn btn-small" onClick={() => open((index + 1) % listeningExercises.length)}>Next exercise <ArrowRight size={14} /></button></>}
          <button type="button" className="text-button" onClick={() => setRevealed(!revealed)}><Eye size={15} /> {revealed ? 'Hide transcript' : 'Show transcript'}</button>
        </div>
        {revealed && <div className="transcript-box"><p>{exercise.passage}</p></div>}
      </section>
    </div>
  )
}
