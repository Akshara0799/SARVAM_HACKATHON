import { Check, Mic, Sparkles } from 'lucide-react'
import { useState, type FormEvent } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { ListenButtons, PhraseLines } from '../components/PhraseLines'
import { useLearner, useLearnerContext } from '../hooks/learnerContext'
import { useLoad } from '../hooks/useLoad'
import { useSpeaker } from '../hooks/useSpeaker'
import { api, errorText } from '../services/api'
import type { CustomLesson } from '../types'

export function LearnPage() {
  const { learner, target } = useLearner()
  const { live } = useLearnerContext()
  const speaker = useSpeaker(target.code)
  const [params, setParams] = useSearchParams()
  const { data, error: loadError } = useLoad(`${learner.id}:${target.code}`, () =>
    Promise.all([api.course(target.code, learner.base_language), api.progress(learner.id)]))
  const [justDone, setJustDone] = useState<string[]>([])
  const [topic, setTopic] = useState('')
  const [custom, setCustom] = useState<CustomLesson | null>(null)
  const [showCustom, setShowCustom] = useState(false)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  const units = data?.[0].units ?? []
  const completed = new Set([...(data?.[1].completed_units ?? []), ...justDone])
  const unit = units.find((item) => item.id === params.get('unit')) ?? units[0]

  function openUnit(id: string) {
    setShowCustom(false)
    setError('')
    setParams({ unit: id })
  }

  async function finish(unitId: string) {
    setError('')
    setBusy(true)
    try {
      await api.completeLesson(learner.id, unitId)
      setJustDone((current) => [...current, unitId])
    } catch (cause) {
      setError(errorText(cause))
    } finally {
      setBusy(false)
    }
  }

  async function createLesson(event: FormEvent) {
    event.preventDefault()
    if (!topic.trim()) return
    setError('')
    setBusy(true)
    try {
      setCustom(await api.customLesson(learner.id, topic.trim()))
      setShowCustom(true)
    } catch (cause) {
      setError(errorText(cause))
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="page-content">
      <div className="page-heading"><div><h1>{target.name} lessons</h1><p>Listen to each phrase, say it aloud, then practise it.</p></div></div>
      {loadError && <p className="error-text" role="alert">{loadError}</p>}
      <div className="lesson-layout">
        <aside>
          <div className="unit-list">
            {units.map((item, index) => (
              <button key={item.id} type="button" className={`unit-option${!showCustom && unit?.id === item.id ? ' active' : ''}`} onClick={() => openUnit(item.id)}>
                <span className={`unit-number${completed.has(item.id) ? ' done' : ''}`}>{completed.has(item.id) ? <Check size={16} aria-label="Done" /> : index + 1}</span>
                <span><strong>{item.title}</strong><small>{item.phrases.length} phrases</small></span>
              </button>
            ))}
            {custom && <button type="button" className={`unit-option${showCustom ? ' active' : ''}`} onClick={() => setShowCustom(true)}><span className="unit-number"><Sparkles size={15} /></span><span><strong>{custom.title}</strong><small>Your AI lesson</small></span></button>}
          </div>
          <form className="custom-lesson card" onSubmit={createLesson}>
            <label htmlFor="topic">Make a lesson on any topic</label>
            <input id="topic" value={topic} onChange={(event) => setTopic(event.target.value)} maxLength={120} placeholder="Cricket, a job interview, a wedding" />
            <button className="btn btn-small" disabled={busy || !topic.trim() || live === false}>{busy ? 'Working…' : 'Create lesson'}</button>
            {live === false && <small>Needs a Sarvam key on the server.</small>}
          </form>
        </aside>
        <section className="card lesson-detail">
          {(error || speaker.error) && <p className="error-text" role="alert">{error || speaker.error}</p>}
          {showCustom && custom ? (
            <>
              <h2>{custom.title}</h2>
              <p className="muted">Written by AI, so check anything important with a fluent speaker.</p>
              {custom.phrases.map((phrase, index) => (
                <div className="phrase-row" key={index}><PhraseLines phrase={phrase} lang={target.code} /><ListenButtons text={phrase.text} {...speaker} /></div>
              ))}
            </>
          ) : unit ? (
            <>
              <h2>{unit.title}</h2>
              <p className="muted">{unit.summary}</p>
              {unit.phrases.map((phrase) => (
                <div className="phrase-row" key={phrase.id}>
                  <PhraseLines phrase={phrase} lang={target.code} />
                  <span className="listen-buttons">
                    <ListenButtons text={phrase.text} {...speaker} />
                    <Link className="icon-button" to={`/speaking?phrase=${phrase.id}`} aria-label={`Practise saying: ${phrase.meaning}`} title="Practise saying it"><Mic size={17} /></Link>
                  </span>
                </div>
              ))}
              <div className="lesson-actions">
                {completed.has(unit.id)
                  ? <span className="feedback-good"><Check size={16} /> Lesson done</span>
                  : <button type="button" className="btn" disabled={busy} onClick={() => finish(unit.id)}>I've learned these</button>}
                <Link className="btn btn-secondary" to={`/quiz?unit=${unit.id}`}>Quiz me on this lesson</Link>
              </div>
            </>
          ) : !loadError && <p className="muted">Loading lessons…</p>}
        </section>
      </div>
    </div>
  )
}
