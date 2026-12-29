import { ArrowLeft } from 'lucide-react'
import { useCallback, useState, type ReactNode } from 'react'
import { Link, Navigate, useParams } from 'react-router-dom'
import { ExerciseRunner } from '../components/ExerciseRunner'
import { FlashCards } from '../components/FlashCards'
import { MatchPairs } from '../components/MatchPairs'
import { SpeakingPractice } from '../components/SpeakingPractice'
import { useLearner, useLearnerContext } from '../hooks/learnerContext'
import { useLoad } from '../hooks/useLoad'
import { api, errorText } from '../services/api'
import { steps } from '../steps'
import type { PathUnit, Phrase, SpeakingResult, Step, Unit } from '../types'

function SpeakStep({ unit, progress, children }: { unit: Unit; progress: PathUnit; children: ReactNode }) {
  const { live } = useLearnerContext()
  const [phraseId, setPhraseId] = useState(unit.phrases[0].id)
  const [said, setSaid] = useState<string[]>([])
  const onResult = useCallback((phrase: Phrase, result: SpeakingResult) => {
    if (result.passed) setSaid((list) => list.includes(phrase.id) ? list : [...list, phrase.id])
  }, [])
  const done = progress.steps.speak || said.length >= progress.speak_goal
  return (
    <>
      {live === false && <p className="status-message notice">Speaking needs a Sarvam key on the server. You can go straight to the test.</p>}
      <p className="muted" aria-live="polite">{done ? 'Step done.' : `Say ${progress.speak_goal} of them well to finish this step. ${said.length} so far in this visit.`}</p>
      <SpeakingPractice phrases={unit.phrases} phraseId={phraseId} onChange={setPhraseId} onResult={onResult} />
      {(done || live === false) && children}
    </>
  )
}

function StepContent({ step, unitId }: { step: Step; unitId: string }) {
  const { learner, target } = useLearner()
  const [round, setRound] = useState(0)
  const [finished, setFinished] = useState(false)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const kind = step === 'listen' ? 'listening' : step === 'test' ? 'test' : null
  const { data, error: loadError } = useLoad(`${round}`, () => Promise.all([
    api.path(learner.id), api.course(target.code, learner.base_language),
    kind ? api.exercises(target.code, learner.base_language, kind, unitId) : null,
  ]))
  const units = data?.[0].levels.flatMap((level) => level.units) ?? []
  const progress = units.find((item) => item.id === unitId)
  const unit = data?.[1].units.find((item) => item.id === unitId)
  if (data && (!unit || !progress?.unlocked)) return <Navigate to="/path" replace />

  async function save(action: () => Promise<unknown>) {
    setError('')
    setSaving(true)
    try {
      await action()
      setFinished(true)
    } catch (cause) {
      setError(errorText(cause))
    } finally {
      setSaving(false)
    }
  }

  const following = steps[steps.findIndex((item) => item.id === step) + 1]
  const nextUnit = units[units.findIndex((item) => item.id === unitId) + 1]
  const goOn = following && (
    <div className="lesson-actions">
      <Link className="btn" to={`/path/${unitId}/${following.id}`}>Next: {following.title}</Link>
      <Link className="btn btn-secondary" to={`/path/${unitId}`}>Back to unit</Link>
    </div>
  )

  return (
    <div className="page-content">
      <Link className="back-link" to={`/path/${unitId}`}><ArrowLeft size={14} /> {unit?.title ?? 'Unit'}</Link>
      <div className="page-heading"><div><h1>{steps.find((item) => item.id === step)!.title}</h1></div></div>
      {(error || loadError) && <p className="error-text" role="alert">{error || loadError}</p>}
      {unit && progress && data && (finished ? (
        <section className="card exercise-card"><h2>{step === 'learn' ? 'You have seen them all' : 'All matched'}</h2>{goOn}</section>
      ) : step === 'learn' ? (
        <FlashCards unit={unit} saving={saving} onDone={() => save(() => api.completeLesson(learner.id, unitId))} />
      ) : step === 'match' ? (
        <MatchPairs phrases={unit.phrases} saving={saving} onDone={(mistakes) => save(() => api.completeMatch(learner.id, unitId, mistakes))} />
      ) : step === 'speak' ? (
        <SpeakStep unit={unit} progress={progress}>{goOn}</SpeakStep>
      ) : data[2] && kind && (
        <ExerciseRunner key={round} questions={data[2].questions} kind={kind} refId={unitId} after={(result) => step === 'listen' ? goOn : (
          <>
            <p className={result.passed ? 'feedback-good' : 'feedback-warn'}>{result.passed ? 'You passed. This unit is done.' : `You need ${data[0].pass_percent}% to pass.`}</p>
            <div className="lesson-actions">
              {!result.passed ? <button type="button" className="btn" onClick={() => setRound(round + 1)}>Try again</button>
                : nextUnit && <Link className="btn" to={`/path/${nextUnit.id}`}>Next unit: {nextUnit.title}</Link>}
              <Link className="btn btn-secondary" to="/path">Back to my path</Link>
            </div>
          </>
        )} />
      ))}
    </div>
  )
}

export function StepPage() {
  const { unitId = '', step = '' } = useParams()
  const known = steps.find((item) => item.id === step)
  if (!known) return <Navigate to={`/path/${unitId}`} replace />
  return <StepContent key={`${unitId}:${step}`} step={known.id} unitId={unitId} />
}
