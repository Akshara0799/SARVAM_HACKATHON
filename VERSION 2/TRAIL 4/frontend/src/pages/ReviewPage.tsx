import { useState } from 'react'
import { Link } from 'react-router-dom'
import { ExerciseRunner } from '../components/ExerciseRunner'
import { useLearner } from '../hooks/learnerContext'
import { useLoad } from '../hooks/useLoad'
import { api } from '../services/api'

export function ReviewPage() {
  const { learner, target } = useLearner()
  const [round, setRound] = useState(0)
  const { data, error } = useLoad(`${learner.id}:${round}`, () => api.review(learner.id))
  return (
    <div className="page-content">
      <div className="page-heading"><div><h1>Review your {target.name}</h1><p>What you know comes back after 1, 3, 7, 14 and 30 days. What you miss comes back straight away.</p></div></div>
      {error && <p className="error-text" role="alert">{error}</p>}
      {data && (data.questions.length ? (
        <ExerciseRunner key={round} questions={data.questions} kind="review" after={() => (
          <div className="lesson-actions"><button type="button" className="btn" onClick={() => setRound(round + 1)}>Check for more</button><Link className="btn btn-secondary" to="/path">Learning path</Link></div>
        )} />
      ) : (
        <section className="card exercise-card"><h2>Nothing to review right now</h2><p className="muted">Finish a unit step and its words will show up here when it is time to see them again.</p><div className="lesson-actions"><Link className="btn" to="/path">Go to my path</Link></div></section>
      ))}
    </div>
  )
}
