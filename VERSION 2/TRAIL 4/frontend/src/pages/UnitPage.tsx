import { ArrowLeft, Check } from 'lucide-react'
import { Link, Navigate, useParams } from 'react-router-dom'
import { ListenButtons, PhraseLines } from '../components/PhraseLines'
import { useLearner } from '../hooks/learnerContext'
import { useLoad } from '../hooks/useLoad'
import { useSpeaker } from '../hooks/useSpeaker'
import { api } from '../services/api'
import { nextStep, steps } from '../steps'

export function UnitPage() {
  const { unitId = '' } = useParams()
  const { learner, target } = useLearner()
  const speaker = useSpeaker(target.code)
  const { data, error } = useLoad(unitId, () =>
    Promise.all([api.path(learner.id), api.course(target.code, learner.base_language)]))
  const progress = data?.[0].levels.flatMap((level) => level.units).find((unit) => unit.id === unitId)
  const unit = data?.[1].units.find((item) => item.id === unitId)
  if (data && !progress?.unlocked) return <Navigate to="/path" replace />
  const next = progress ? nextStep(progress) : null

  return (
    <div className="page-content">
      <Link className="back-link" to="/path"><ArrowLeft size={14} /> Learning path</Link>
      {error && <p className="error-text" role="alert">{error}</p>}
      {unit && progress && (
        <>
          <div className="page-heading"><div><h1>{unit.title}</h1><p>{unit.summary}</p></div>{progress.completed && <span className="status-pill good"><Check size={14} /> Unit done</span>}</div>
          <ol className="step-list">
            {steps.map((step, index) => {
              const done = progress.steps[step.id]
              return (
                <li key={step.id}>
                  <Link className={`step-card card${step.id === next && !progress.completed ? ' current' : ''}`} to={`/path/${unitId}/${step.id}`}>
                    <span className={`unit-node${done ? ' done' : ''}`}>{done ? <Check size={18} aria-label="Done" /> : index + 1}</span>
                    <strong>{step.title}</strong>
                    <small>{step.id === 'speak' && !done && progress.spoken > 0 ? `${progress.spoken} of ${progress.speak_goal} said well`
                      : step.id === 'test' && !done && progress.best_test !== null ? `Best so far ${progress.best_test}%` : step.about}</small>
                  </Link>
                </li>
              )
            })}
          </ol>
          <section className="card lesson-detail">
            <h2>{unit.kind === 'words' ? 'Words' : 'Phrases'} in this unit</h2>
            {unit.note && <p className="unit-note"><strong>Good to know.</strong> {unit.note}</p>}
            {speaker.error && <p className="error-text" role="alert">{speaker.error}</p>}
            {unit.phrases.map((phrase) => <div className="phrase-row" key={phrase.id}><PhraseLines phrase={phrase} lang={target.code} /><ListenButtons text={phrase.text} {...speaker} /></div>)}
          </section>
        </>
      )}
    </div>
  )
}
