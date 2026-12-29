import { ArrowRight, Check, Loader2, Snail, Volume2, X } from 'lucide-react'
import { useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { ListenButtons, PhraseLines } from '../components/PhraseLines'
import { useLearner } from '../hooks/learnerContext'
import { useLoad } from '../hooks/useLoad'
import { SLOW_PACE, useSpeaker } from '../hooks/useSpeaker'
import { api, errorText } from '../services/api'

const QUESTION_COUNT = 5

export function ExercisePage({ kind }: { kind: 'listening' | 'quiz' }) {
  const { learner, target } = useLearner()
  const speaker = useSpeaker(target.code)
  const [params, setParams] = useSearchParams()
  const course = useLoad(`${target.code}:${learner.base_language}`, () => api.course(target.code, learner.base_language))
  const unitId = params.get('unit') ?? ''
  const [round, setRound] = useState(0)
  const exercise = useLoad(`${unitId}:${round}`, () => api.exercises(target.code, learner.base_language, unitId, QUESTION_COUNT))
  const [answers, setAnswers] = useState<string[]>([])
  const [position, setPosition] = useState(0)
  const [revealed, setRevealed] = useState(false)
  const [result, setResult] = useState<{ correct: number; total: number } | null>(null)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  const questions = exercise.data?.questions ?? []
  const question = questions[position]
  const chosen = answers[position]
  const listening = kind === 'listening'

  function reset() {
    speaker.stop()
    setAnswers([])
    setPosition(0)
    setRevealed(false)
    setResult(null)
    setError('')
    setRound((value) => value + 1)
  }

  function changeUnit(id: string) {
    reset()
    setParams(id ? { unit: id } : {})
  }

  async function next() {
    speaker.stop()
    if (position < questions.length - 1) {
      setPosition(position + 1)
      setRevealed(false)
      return
    }
    setError('')
    setSaving(true)
    try {
      setResult(await api.completeExercise({
        learner_id: learner.id, kind, unit_id: unitId || null,
        answers: questions.map((item, index) => ({ phrase_id: item.phrase.id, chosen_id: answers[index] })),
      }))
    } catch (cause) {
      setError(errorText(cause))
    } finally {
      setSaving(false)
    }
  }

  function optionClass(id: string): string {
    if (!chosen) return 'answer-option'
    if (id === question.phrase.id) return 'answer-option correct'
    return id === chosen ? 'answer-option incorrect' : 'answer-option'
  }

  const problem = error || speaker.error || exercise.error || course.error
  return (
    <div className="page-content">
      <div className="page-heading">
        <div><h1>{listening ? `Understand spoken ${target.name}` : `${target.name} quiz`}</h1><p>{listening ? 'Listen, then choose what it means.' : `Choose the right way to say it in ${target.name}.`}</p></div>
        <select className="select" aria-label="Lesson" value={unitId} onChange={(event) => changeUnit(event.target.value)}>
          <option value="">All lessons</option>
          {course.data?.units.map((unit) => <option key={unit.id} value={unit.id}>{unit.title}</option>)}
        </select>
      </div>
      {problem && <p className="error-text" role="alert">{problem}</p>}
      {result ? (
        <section className="card exercise-card" aria-live="polite">
          <h2>You got {result.correct} of {result.total} right</h2>
          {questions.some((item, index) => item.phrase.id !== answers[index]) && <p className="muted">Phrases to review:</p>}
          {questions.filter((item, index) => item.phrase.id !== answers[index]).map((item) => (
            <div className="phrase-row" key={item.phrase.id}><PhraseLines phrase={item.phrase} lang={target.code} /><ListenButtons text={item.phrase.text} {...speaker} /></div>
          ))}
          <div className="lesson-actions"><button type="button" className="btn" onClick={reset}>Practise again</button><Link className="btn btn-secondary" to="/progress">See my progress</Link></div>
        </section>
      ) : question ? (
        <section className="card exercise-card">
          <p className="muted">Question {position + 1} of {questions.length}</p>
          {listening ? (
            <div className="listen-prompt">
              <button type="button" className="btn" disabled={Boolean(speaker.loadingText)} onClick={() => speaker.speak(question.phrase.text)}>{speaker.loadingText ? <Loader2 size={18} className="spin" /> : <Volume2 size={18} />} Play</button>
              <button type="button" className="btn btn-secondary" disabled={Boolean(speaker.loadingText)} onClick={() => speaker.speak(question.phrase.text, SLOW_PACE)}><Snail size={18} /> Play slowly</button>
              {!chosen && !revealed && <button type="button" className="text-button" onClick={() => setRevealed(true)}>Show the words</button>}
            </div>
          ) : <h2>{question.phrase.meaning}</h2>}
          {listening && revealed && !chosen && <p className="revealed" lang={target.code}>{question.phrase.text}</p>}
          <div className="answer-grid">
            {question.options.map((option) => (
              <button key={option.id} type="button" className={optionClass(option.id)} disabled={Boolean(chosen)} onClick={() => setAnswers([...answers, option.id])}>
                <span>{listening ? option.meaning : <><strong lang={target.code}>{option.text}</strong>{option.romanization && <em>{option.romanization}</em>}</>}</span>
                {chosen && option.id === question.phrase.id && <Check size={16} aria-label="Correct answer" />}
                {chosen === option.id && chosen !== question.phrase.id && <X size={16} aria-label="Your answer" />}
              </button>
            ))}
          </div>
          {chosen && (
            <div className="answer-feedback" aria-live="polite">
              <strong className={chosen === question.phrase.id ? 'feedback-good' : 'feedback-bad'}>{chosen === question.phrase.id ? 'Correct' : 'Not quite. The answer is:'}</strong>
              <div className="phrase-row"><PhraseLines phrase={question.phrase} lang={target.code} /><ListenButtons text={question.phrase.text} {...speaker} /></div>
              <button type="button" className="btn" disabled={saving} onClick={next}>{position < questions.length - 1 ? 'Next question' : saving ? 'Saving…' : 'See my result'} <ArrowRight size={15} /></button>
            </div>
          )}
        </section>
      ) : !problem && <p className="muted">Loading questions…</p>}
    </div>
  )
}
