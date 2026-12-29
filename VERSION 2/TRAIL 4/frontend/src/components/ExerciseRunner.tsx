import { ArrowRight, Check, Loader2, Snail, Volume2, X } from 'lucide-react'
import { useState, type ReactNode } from 'react'
import { useLearner } from '../hooks/learnerContext'
import { SLOW_PACE, useSpeaker } from '../hooks/useSpeaker'
import { api, errorText } from '../services/api'
import type { ExerciseKind, ExerciseResult, Question } from '../types'
import { ListenButtons, PhraseLines } from './PhraseLines'

type Props = {
  questions: Question[]
  kind: ExerciseKind
  refId?: string
  /** Buttons and any message shown under the result. */
  after: (result: ExerciseResult) => ReactNode
}

const prompts = {
  listen: 'What does it mean?', recall: 'How do you say this?', recognise: 'What does this mean?', build: 'Put the words in order',
}

export function ExerciseRunner({ questions, kind, refId = '', after }: Props) {
  const { learner, target } = useLearner()
  const speaker = useSpeaker(target.code)
  const [answers, setAnswers] = useState<string[]>([])
  const [position, setPosition] = useState(0)
  const [picked, setPicked] = useState<number[]>([])
  const [revealed, setRevealed] = useState(false)
  const [result, setResult] = useState<ExerciseResult | null>(null)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  const question = questions[position]
  const answered = answers.length > position
  const chosen = answers[position]
  const correct = answered && chosen === question.phrase.id
  const missed = questions.filter((item, index) => item.phrase.id !== answers[index])

  function checkBuild() {
    const built = picked.map((tile) => question.tiles![tile]).join(' ')
    setAnswers([...answers, built === question.phrase.text ? question.phrase.id : ''])
  }

  async function next() {
    speaker.stop()
    if (position < questions.length - 1) {
      setPosition(position + 1)
      setPicked([])
      setRevealed(false)
      return
    }
    setError('')
    setSaving(true)
    try {
      setResult(await api.completeExercise({
        learner_id: learner.id, kind, ref: refId,
        answers: questions.map((item, index) => ({ phrase_id: item.phrase.id, chosen_id: answers[index] })),
      }))
    } catch (cause) {
      setError(errorText(cause))
    } finally {
      setSaving(false)
    }
  }

  function optionClass(id: string): string {
    if (!answered) return 'answer-option'
    if (id === question.phrase.id) return 'answer-option correct'
    return id === chosen ? 'answer-option incorrect' : 'answer-option'
  }

  const problem = (error || speaker.error) && <p className="error-text" role="alert">{error || speaker.error}</p>

  if (result) {
    return (
      <section className="card exercise-card" aria-live="polite">
        <h2>You got {result.correct} of {result.total} right</h2>
        {problem}
        {missed.length > 0 && <p className="muted">These will come back in Review:</p>}
        {missed.map((item) => (
          <div className="phrase-row" key={item.phrase.id}><PhraseLines phrase={item.phrase} lang={target.code} /><ListenButtons text={item.phrase.text} {...speaker} /></div>
        ))}
        {after(result)}
      </section>
    )
  }

  return (
    <section className="card exercise-card">
      <div className="step-progress" role="progressbar" aria-label="Questions answered" aria-valuemin={0} aria-valuemax={questions.length} aria-valuenow={answers.length}><span style={{ width: `${(answers.length / questions.length) * 100}%` }} /></div>
      {problem}
      <p className="muted">{prompts[question.mode]}</p>
      {question.mode === 'listen' && (
        <div className="listen-prompt">
          <button type="button" className="btn" disabled={Boolean(speaker.loadingText)} onClick={() => speaker.speak(question.phrase.text)}>{speaker.loadingText ? <Loader2 size={18} className="spin" /> : <Volume2 size={18} />} Play</button>
          <button type="button" className="btn btn-secondary" disabled={Boolean(speaker.loadingText)} onClick={() => speaker.speak(question.phrase.text, SLOW_PACE)}><Snail size={18} /> Play slowly</button>
          {!answered && !revealed && <button type="button" className="text-button" onClick={() => setRevealed(true)}>Show the words</button>}
        </div>
      )}
      {question.mode === 'listen' && revealed && !answered && <p className="revealed" lang={target.code}>{question.phrase.text}</p>}
      {question.mode === 'recognise' && <h2 lang={target.code}>{question.phrase.text}</h2>}
      {(question.mode === 'recall' || question.mode === 'build') && <h2>{question.phrase.meaning}</h2>}

      {question.mode === 'build' && question.tiles ? (
        <>
          <div className="build-line" lang={target.code} aria-label="Your sentence">
            {picked.map((tile) => <button type="button" key={tile} className="tile" disabled={answered} onClick={() => setPicked(picked.filter((item) => item !== tile))}>{question.tiles![tile]}</button>)}
          </div>
          {!answered && (
            <>
              <div className="tile-row" lang={target.code}>
                {question.tiles.map((word, tile) => <button type="button" key={tile} className="tile" disabled={picked.includes(tile)} onClick={() => setPicked([...picked, tile])}>{word}</button>)}
              </div>
              <button type="button" className="btn" disabled={!picked.length} onClick={checkBuild}>Check</button>
            </>
          )}
        </>
      ) : (
        <div className="answer-grid">
          {question.options.map((option) => (
            <button key={option.id} type="button" className={optionClass(option.id)} disabled={answered} onClick={() => setAnswers([...answers, option.id])}>
              <span>{question.mode === 'recall' ? <><strong lang={target.code}>{option.text}</strong>{option.romanization && <em>{option.romanization}</em>}</> : option.meaning}</span>
              {answered && option.id === question.phrase.id && <Check size={16} aria-label="Correct answer" />}
              {chosen === option.id && !correct && <X size={16} aria-label="Your answer" />}
            </button>
          ))}
        </div>
      )}
      {answered && (
        <div className="answer-feedback" aria-live="polite">
          <strong className={correct ? 'feedback-good' : 'feedback-bad'}>{correct ? 'Correct' : 'Not quite. The answer is:'}</strong>
          <div className="phrase-row"><PhraseLines phrase={question.phrase} lang={target.code} /><ListenButtons text={question.phrase.text} {...speaker} /></div>
          <button type="button" className="btn" disabled={saving} onClick={next}>{position < questions.length - 1 ? 'Next question' : saving ? 'Saving…' : 'See my result'} <ArrowRight size={15} /></button>
        </div>
      )}
    </section>
  )
}
