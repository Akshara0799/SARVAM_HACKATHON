import { useState } from 'react'
import { Link, Navigate, useParams } from 'react-router-dom'
import { ExerciseRunner } from '../components/ExerciseRunner'
import { useLearner } from '../hooks/learnerContext'
import { useLoad } from '../hooks/useLoad'
import { api } from '../services/api'

export function CheckpointPage() {
  const { levelId = '' } = useParams()
  const { learner, target } = useLearner()
  const [round, setRound] = useState(0)
  const { data, error } = useLoad(`${levelId}:${round}`, () =>
    Promise.all([api.path(learner.id), api.exercises(target.code, learner.base_language, 'checkpoint', levelId)]))
  const level = data?.[0].levels.find((item) => item.id === levelId)
  if (data && !level?.unlocked) return <Navigate to="/path" replace />
  return (
    <div className="page-content">
      <div className="page-heading"><div><h1>{level ? `${level.title}: level test` : 'Level test'}</h1><p>Get {data?.[0].pass_percent ?? 80}% right to finish the whole level and open the next one.</p></div></div>
      {error && <p className="error-text" role="alert">{error}</p>}
      {data && (
        <ExerciseRunner key={round} questions={data[1].questions} kind="checkpoint" refId={levelId} after={(result) => (
          <>
            <p className={result.passed ? 'feedback-good' : 'feedback-warn'}>{result.passed ? 'Level finished.' : 'Not passed yet. The units in this level will help.'}</p>
            <div className="lesson-actions"><Link className="btn" to="/path">Back to my path</Link>{!result.passed && <button type="button" className="btn btn-secondary" onClick={() => setRound(round + 1)}>Try again</button>}</div>
          </>
        )} />
      )}
    </div>
  )
}
