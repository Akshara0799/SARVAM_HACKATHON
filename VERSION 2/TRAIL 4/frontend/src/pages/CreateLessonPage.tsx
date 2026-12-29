import { ArrowLeft } from 'lucide-react'
import { useState, type FormEvent } from 'react'
import { Link } from 'react-router-dom'
import { ListenButtons, PhraseLines } from '../components/PhraseLines'
import { useLearner, useLearnerContext } from '../hooks/learnerContext'
import { useSpeaker } from '../hooks/useSpeaker'
import { api, errorText } from '../services/api'
import type { CustomLesson } from '../types'

export function CreateLessonPage() {
  const { learner, target } = useLearner()
  const { live } = useLearnerContext()
  const speaker = useSpeaker(target.code)
  const [topic, setTopic] = useState('')
  const [lesson, setLesson] = useState<CustomLesson | null>(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  async function create(event: FormEvent) {
    event.preventDefault()
    setError('')
    setBusy(true)
    try {
      setLesson(await api.customLesson(learner.id, topic.trim()))
    } catch (cause) {
      setError(errorText(cause))
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="page-content">
      <Link className="back-link" to="/path"><ArrowLeft size={14} /> Learning path</Link>
      <div className="page-heading"><div><h1>Make your own lesson</h1><p>Type a topic and the AI writes six useful {target.name} phrases.</p></div></div>
      <form className="topic-form" onSubmit={create}>
        <input aria-label="Topic" value={topic} onChange={(event) => setTopic(event.target.value)} maxLength={120} placeholder="Cricket, a job interview, a wedding" />
        <button className="btn" disabled={busy || !topic.trim() || live === false}>{busy ? 'Writing…' : 'Create lesson'}</button>
      </form>
      {live === false && <p className="muted">This needs a Sarvam key on the server.</p>}
      {(error || speaker.error) && <p className="error-text" role="alert">{error || speaker.error}</p>}
      {lesson && (
        <section className="card lesson-detail">
          <h2>{lesson.title}</h2>
          <p className="muted">Written by AI, so check anything important with a fluent speaker. It is not saved.</p>
          {lesson.phrases.map((phrase, index) => <div className="phrase-row" key={index}><PhraseLines phrase={phrase} lang={target.code} /><ListenButtons text={phrase.text} {...speaker} /></div>)}
        </section>
      )}
    </div>
  )
}
