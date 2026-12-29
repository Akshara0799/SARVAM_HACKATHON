import { Flame, ListChecks, MessageCircle, Mic2 } from 'lucide-react'
import { Link } from 'react-router-dom'
import { ShowDeviceCode } from '../components/DeviceCode'
import { useLearner, useLearnerContext } from '../hooks/learnerContext'
import { useLoad } from '../hooks/useLoad'
import { api } from '../services/api'
import type { ActivityKind } from '../types'

const kindLabels: Record<ActivityKind, string> = {
  lesson: 'Learned new words', match: 'Match', conversation: 'AI conversation', speaking: 'Speaking practice', listening: 'Listening practice',
  quiz: 'Quiz', test: 'Unit test', checkpoint: 'Level test', review: 'Review',
}

const percent = (value: number | null) => value === null ? 'Not tried yet' : `${value}% average`

export function ProgressPage() {
  const { learner, target } = useLearner()
  const { languageOf } = useLearnerContext()
  const { data: progress, error } = useLoad(`${learner.id}:${target.code}`, () => api.progress(learner.id))
  const { data: course } = useLoad(`${target.code}:${learner.base_language}`, () => api.course(target.code, learner.base_language))
  const { data: scenarios } = useLoad('scenarios', api.scenarios)
  const { data: path } = useLoad(`path:${learner.id}:${target.code}`, () => api.path(learner.id))
  const titleOf = (ref: string) =>
    course?.units.find((unit) => unit.id === ref)?.title ?? scenarios?.find((item) => item.id === ref)?.title
    ?? path?.levels.find((item) => item.id === ref)?.title
  const max = Math.max(1, ...(progress?.week.map((day) => day.count) ?? []))

  return (
    <div className="page-content">
      <div className="page-heading"><div><h1>Your {target.name} progress</h1><p>Counted from the practice you finish in this app.</p></div></div>
      {error && <p className="error-text" role="alert">{error}</p>}
      {progress && (
        <>
          <div className="stat-grid">
            <article className="stat-card card"><span className="stat-icon"><Flame /></span><div><small>Day streak</small><strong>{progress.streak}</strong></div></article>
            <article className="stat-card card"><span className="stat-icon"><MessageCircle /></span><div><small>Messages to your partner</small><strong>{progress.counts.conversation}</strong></div></article>
            <article className="stat-card card"><span className="stat-icon"><Mic2 /></span><div><small>Phrases spoken</small><strong>{progress.counts.speaking}</strong></div></article>
            <article className="stat-card card"><span className="stat-icon"><ListChecks /></span><div><small>Reviews finished</small><strong>{progress.counts.review}</strong></div></article>
          </div>
          <div className="grid-2 progress-panels">
            <section className="card chart-card">
              <h2>Activities in the last 7 days</h2>
              <div className="bar-chart">
                {progress.week.map((day) => (
                  <div key={day.date}><b>{day.count || ''}</b><span style={{ height: `${(day.count / max) * 75}%` }} /><small>{new Date(`${day.date}T12:00`).toLocaleDateString('en', { weekday: 'short' })}</small></div>
                ))}
              </div>
              {progress.languages.length > 1 && <p className="muted">All languages together: {progress.languages.map((item) => `${languageOf(item.code).name} ${item.count}`).join(', ')}</p>}
            </section>
            <section className="card chart-card">
              <h2>Skills</h2>
              <dl className="skill-list">
                <div><dt>Speaking</dt><dd>{percent(progress.average_scores.speaking)}</dd></div>
                <div><dt>Listening</dt><dd>{percent(progress.average_scores.listening)}</dd></div>
                <div><dt>Unit tests</dt><dd>{percent(progress.average_scores.test)}</dd></div>
                <div><dt>Units</dt><dd>{path ? `${path.units_done} of ${path.units_total} done` : '–'}</dd></div>
              </dl>
            </section>
          </div>
          <section className="card chart-card recent-card">
            <h2>Recent activity</h2>
            {progress.recent.length === 0 && <p className="muted">Nothing yet. <Link className="inline-link" to="/path">Start your first unit</Link></p>}
            {progress.recent.map((item, index) => (
              <div className="activity-row" key={index}>
                <span><strong>{kindLabels[item.kind]}</strong><small lang={item.text ? target.code : undefined}>{item.text ?? titleOf(item.ref) ?? 'All units'}</small></span>
                <span className="activity-side">{item.score !== null && <b>{item.score}%</b>}<small>{new Date(item.created_at).toLocaleString([], { dateStyle: 'medium', timeStyle: 'short' })}</small></span>
              </div>
            ))}
          </section>
          <ShowDeviceCode learnerId={learner.id} />
        </>
      )}
    </div>
  )
}
