import { Check, Lock, MessageCircle, RotateCcw, Sparkles, Trophy } from 'lucide-react'
import { Link } from 'react-router-dom'
import { useLearner } from '../hooks/learnerContext'
import { useLoad } from '../hooks/useLoad'
import { api } from '../services/api'
import { nextStep, steps, stepTitle } from '../steps'
import type { PathUnit } from '../types'

function UnitRow({ unit, number, current }: { unit: PathUnit; number: number; current: boolean }) {
  const next = nextStep(unit)
  const done = steps.filter((step) => unit.steps[step.id]).length
  const body = (
    <>
      <span className={`unit-node${unit.completed ? ' done' : current ? ' current' : ''}`}>{unit.completed ? <Check size={20} /> : unit.unlocked ? number : <Lock size={16} />}</span>
      <span className="unit-copy">
        <strong>{unit.title}</strong>
        <small>{unit.summary}</small>
        <span className="step-dots" aria-hidden="true">{steps.map((step) => <i key={step.id} className={unit.completed || unit.steps[step.id] ? 'done' : ''} />)}</span>
      </span>
      <span className="unit-state">{unit.completed ? 'Done' : !unit.unlocked ? 'Locked' : current && next ? `${done ? 'Continue' : 'Start'}: ${stepTitle(next)}` : 'Open'}</span>
    </>
  )
  return unit.unlocked
    ? <li><Link className={`unit-row${current ? ' current' : ''}`} to={`/path/${unit.id}`}>{body}</Link></li>
    : <li><div className="unit-row locked">{body}</div></li>
}

export function PathPage() {
  const { learner, target } = useLearner()
  const { data: path, error } = useLoad(`${learner.id}:${target.code}`, () => api.path(learner.id))
  const numbers = new Map(path?.levels.flatMap((level) => level.units).map((unit, index) => [unit.id, index + 1]))
  return (
    <div className="page-content">
      <div className="page-heading">
        <div><h1>Your {target.name} path</h1><p>{path ? `${path.units_done} of ${path.units_total} units done. You know ${path.items_known} words and phrases.` : 'Learn, match, listen, speak, then take the test.'}</p></div>
        {path && path.review_due > 0 && <Link className="btn btn-secondary" to="/review"><RotateCcw size={15} /> Review {path.review_due} due</Link>}
      </div>
      {error && <p className="error-text" role="alert">{error}</p>}
      {path?.levels.map((level, index) => (
        <section className={`card level-card${level.unlocked ? '' : ' locked'}`} key={level.id} aria-labelledby={`level-${level.id}`}>
          <div className="level-head">
            <div><h2 id={`level-${level.id}`}>Level {index + 1}: {level.title}</h2><p>{level.summary}</p></div>
            {level.completed ? <span className="status-pill good"><Trophy size={14} /> Level done</span>
              : level.unlocked && <Link className="btn btn-secondary btn-small" to={`/checkpoint/${level.id}`}>Know this already? Take the level test</Link>}
          </div>
          <ol className="unit-path">
            {level.units.map((unit) => <UnitRow key={unit.id} unit={unit} number={numbers.get(unit.id) ?? 0} current={path.next?.unit_id === unit.id} />)}
          </ol>
          {level.completed && <Link className="inline-link level-talk" to={`/conversation?scenario=${level.scenario}`}><MessageCircle size={16} /> Use it in a conversation</Link>}
        </section>
      ))}
      {path && <p><Link className="inline-link level-talk" to="/create"><Sparkles size={16} /> Make your own lesson on any topic</Link></p>}
    </div>
  )
}
