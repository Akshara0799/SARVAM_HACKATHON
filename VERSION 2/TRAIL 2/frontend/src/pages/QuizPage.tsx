import { ArrowRight, Check, CircleHelp, LoaderCircle, RotateCcw, Sparkles, Trophy } from 'lucide-react'
import { useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { api } from '../services/api'
import type { Quiz } from '../types'
import { useStudent } from '../hooks/useStudent'

export function QuizPage() {
  const { student } = useStudent()
  const [searchParams] = useSearchParams()
  const [quiz, setQuiz] = useState<Quiz | null>(null)
  const [answers, setAnswers] = useState<number[]>([])
  const [result, setResult] = useState<{ score: number; passed: boolean; correct_answers: number[] } | null>(null)
  const lessonId = Number(searchParams.get('lesson')) || undefined
  const lessonTopic = searchParams.get('topic') || ''
  const reviewing = searchParams.has('review')
  const [topic, setTopic] = useState(() => searchParams.get('topic') || student?.focus || student?.target_role || '')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function generate(review = false) {
    if (!student) {
      setError('Create a learner profile before starting a quiz.')
      return
    }
    const subject = topic.trim()
    if (!subject && !review) {
      setError('Add a topic you would like to practice.')
      return
    }
    setLoading(true)
    setError('')
    setResult(null)
    setAnswers([])
    try {
      const generated = review
        ? await api.reviewQuiz(student.id)
        : await api.generateQuiz({
          user_id: student.id, topic: subject, question_count: 5,
          // Editing the topic turns a lesson quiz into a general one.
          lesson_id: lessonId && subject === lessonTopic ? lessonId : undefined,
        })
      setQuiz(generated)
      setAnswers(generated.questions.map(() => -1))
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Could not create this quiz.')
    } finally {
      setLoading(false)
    }
  }

  async function submitAnswers() {
    if (!quiz || answers.some((answer) => answer < 0)) return
    if (!student) {
      setError('Create a learner profile to save and evaluate your quiz.')
      return
    }
    setLoading(true)
    setError('')
    try {
      const evaluation = await api.evaluateQuiz({ quiz_id: quiz.quiz_id, user_id: student.id, answers })
      setResult(evaluation)
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Could not evaluate your answers.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="page-content">
      <div className="page-heading"><div><p className="eyebrow">PRACTICE IS PROGRESS</p><h1>Give your learning a quick check</h1><p>Get a few questions, see what’s sticking, and learn from what isn’t yet.</p></div><span className="hero-note"><span className="step-dot"><Trophy size={14} /></span> No pressure, just practice</span></div>
      {!student && <div className="status-message" role="alert">Create a learner profile to save your quiz results. <Link to="/onboarding">Start here.</Link></div>}
      {error && <div className="status-message" role="alert">{error}</div>}
      <div className="quiz-layout">
        <section className="quiz-card card">
          <div className="section-title"><h2>{quiz ? quiz.title : 'Choose a topic to practice'}</h2>{quiz && <button className="btn btn-secondary btn-small" onClick={() => void generate()} disabled={loading}><RotateCcw size={13} /> New quiz</button>}</div>
          {!quiz && <div className="field" style={{ maxWidth: 470, margin: '25px auto 9px' }}><label htmlFor="quiz-topic">What are you learning?</label><input id="quiz-topic" value={topic} onChange={(event) => setTopic(event.target.value)} placeholder="e.g. Python basics, public speaking" />{lessonId && topic.trim() === lessonTopic && <small className="muted">Questions will come from this lesson.</small>}</div>}
          {!quiz && <div style={{ textAlign: 'center', padding: '12px 0 20px' }}><button className="btn" disabled={loading || !student} onClick={() => void generate()}>{loading ? <><LoaderCircle size={15} className="spin" /> Preparing questions…</> : <>Create my quiz <ArrowRight size={14} /></>}</button> <button className={`btn${reviewing ? '' : ' btn-secondary'}`} disabled={loading || !student} onClick={() => void generate(true)}><RotateCcw size={14} /> Retry missed questions</button></div>}
          {quiz && quiz.questions.map((question, index) => (
            <article className="quiz-question" key={`${quiz.quiz_id}-${index}`}>
              <h3><span style={{ color: '#9189e8', marginRight: 7 }}>0{index + 1}</span>{question.question}</h3>
              {question.options.map((option, optionIndex) => {
                const selected = answers[index] === optionIndex
                const correct = Boolean(result && question.answer_index === optionIndex)
                const incorrect = Boolean(result && selected && question.answer_index !== optionIndex)
                return (
                  <button
                    type="button"
                    key={option}
                    className={`option${selected ? ' selected' : ''}${correct ? ' correct' : ''}${incorrect ? ' incorrect' : ''}`}
                    disabled={!!result}
                    onClick={() => setAnswers((current) => current.map((answer, answerIndex) => answerIndex === index ? optionIndex : answer))}
                  >
                    <span className="option-key">{String.fromCharCode(65 + optionIndex)}</span>{option}
                    {correct && <Check size={14} style={{ marginLeft: 'auto' }} />}
                  </button>
                )
              })}
              {result && <div className="feedback-item"><strong>{result.correct_answers.includes(index) ? 'That’s right.' : `The correct answer is ${String.fromCharCode(65 + question.answer_index)}.`}</strong> {question.explanation}</div>}
            </article>
          ))}
          {quiz && !result && <button className="btn" style={{ marginTop: 8 }} disabled={loading || answers.some((answer) => answer < 0)} onClick={() => void submitAnswers()}>{loading ? <><LoaderCircle size={15} className="spin" /> Checking your answers…</> : <>See how I did <ArrowRight size={14} /></>}</button>}
          {quiz && result && <div className="status-message" style={{ borderColor: result.passed ? '#d7f0e4' : '#e8e4fc', background: result.passed ? '#f3fbf7' : '#f8f7ff', color: result.passed ? '#388666' : '#5c56a8' }}><strong>{result.passed ? 'Lovely work—you’ve got this.' : 'Good practice. You’re building understanding.'}</strong> You got {result.correct_answers.length} out of {quiz.questions.length} correct.</div>}
        </section>
        <aside className="quiz-side">
          <div className="quiz-side-card card"><h3>Your practice session</h3><div className="quiz-score">{result ? `${Math.round(result.score * 100)}%` : quiz ? `${answers.filter((answer) => answer >= 0).length}/${quiz.questions.length}` : '5'}</div><p className="muted" style={{ fontSize: 10, textAlign: 'center' }}>{result ? 'Quiz score' : quiz ? 'Questions answered' : 'Short questions, useful feedback'}</p>{result && <button className="btn btn-secondary btn-small" style={{ width: '100%', marginTop: 15 }} onClick={() => void generate()}><RotateCcw size={13} /> Try another quiz</button>}</div>
          <div className="quiz-side-card card"><h3><Sparkles size={14} style={{ verticalAlign: 'middle', marginRight: 5, color: '#736ade' }} />A helpful reminder</h3><p className="muted" style={{ fontSize: 10, lineHeight: 1.7 }}>A quiz is a chance to notice what you know—and what you’d like to explore next. Take your time.</p></div>
          <div className="quiz-side-card card"><h3><CircleHelp size={14} style={{ verticalAlign: 'middle', marginRight: 5, color: '#736ade' }} />Need a hint?</h3><p className="muted" style={{ fontSize: 10, lineHeight: 1.7 }}>Ask your tutor to explain a concept before you try again.</p><Link className="weak-chip" to="/tutor">Practice with tutor <ArrowRight size={12} /></Link></div>
        </aside>
      </div>
    </div>
  )
}
