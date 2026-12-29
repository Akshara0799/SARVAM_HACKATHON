import { useSearchParams } from 'react-router-dom'
import { SpeakingPractice } from '../components/SpeakingPractice'
import { useLearner } from '../hooks/learnerContext'
import { useLoad } from '../hooks/useLoad'
import { api } from '../services/api'

export function SpeakingPage() {
  const { learner, target } = useLearner()
  const [params, setParams] = useSearchParams()
  const course = useLoad(`${target.code}:${learner.base_language}`, () => api.course(target.code, learner.base_language))
  const units = course.data?.units ?? []
  const phrases = units.flatMap((unit) => unit.phrases)
  const phrase = phrases.find((item) => item.id === params.get('phrase')) ?? phrases[0]

  return (
    <div className="page-content">
      <div className="page-heading">
        <div><h1>Say it in {target.name}</h1><p>Listen, then record yourself saying it.</p></div>
        {phrase && (
          <select className="select" aria-label="Unit" value={phrase.unit_id}
            onChange={(event) => setParams({ phrase: units.find((unit) => unit.id === event.target.value)!.phrases[0].id })}>
            {units.map((unit) => <option key={unit.id} value={unit.id}>{unit.title}</option>)}
          </select>
        )}
      </div>
      {course.error && <p className="error-text" role="alert">{course.error}</p>}
      {phrase && <SpeakingPractice key={phrase.unit_id} phrases={phrases} phraseId={phrase.id} onChange={(id) => setParams({ phrase: id })} />}
    </div>
  )
}
