import { useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { ExerciseRunner } from '../components/ExerciseRunner'
import { useLearner } from '../hooks/learnerContext'
import { useLoad } from '../hooks/useLoad'
import { api } from '../services/api'

export function ExercisePage({ kind }: { kind: 'listening' | 'quiz' }) {
  const { learner, target } = useLearner()
  const [params, setParams] = useSearchParams()
  const [round, setRound] = useState(0)
  const unitId = params.get('unit') ?? ''
  const key = `${unitId}:${round}`
  const course = useLoad(`${target.code}:${learner.base_language}`, () => api.course(target.code, learner.base_language))
  const exercise = useLoad(key, () => api.exercises(target.code, learner.base_language, kind, unitId))
  const listening = kind === 'listening'
  const problem = exercise.error || course.error

  return (
    <div className="page-content">
      <div className="page-heading">
        <div><h1>{listening ? `Understand spoken ${target.name}` : `${target.name} quiz`}</h1><p>{listening ? 'Listen, then choose what it means.' : `Choose the right way to say it in ${target.name}.`}</p></div>
        <select className="select" aria-label="Unit" value={unitId} onChange={(event) => setParams(event.target.value ? { unit: event.target.value } : {})}>
          <option value="">All units</option>
          {course.data?.units.map((unit) => <option key={unit.id} value={unit.id}>{unit.title}</option>)}
        </select>
      </div>
      {problem && <p className="error-text" role="alert">{problem}</p>}
      {exercise.data ? (
        <ExerciseRunner key={key} questions={exercise.data.questions} kind={kind} refId={unitId} after={() => (
          <div className="lesson-actions"><button type="button" className="btn" onClick={() => setRound(round + 1)}>Practise again</button><Link className="btn btn-secondary" to="/path">Learning path</Link></div>
        )} />
      ) : !problem && <p className="muted">Loading questions…</p>}
    </div>
  )
}
