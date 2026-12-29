import { Clock3, Flame, MessageCircle, Type } from 'lucide-react'
import { Link } from 'react-router-dom'
import { listeningExercises, sentences } from '../content'
import { useStudent } from '../hooks/studentContext'
import { useLoad } from '../hooks/useLoad'
import { api } from '../services/api'
import type { ActivityKind } from '../types'

const kindLabels: Record<ActivityKind, string> = {
  conversation: 'AI conversation', speaking: 'Imitation studio', listening: 'Listening lab',
}

function spokenTime(seconds: number) {
  return seconds < 60 ? `${seconds} sec` : `${Math.round(seconds / 60)} min`
}

export function ProgressPage() {
  const student = useStudent()
  const { data: progress, error } = useLoad(String(student.id), () => api.progress(student.id))
  const { data: scenarios } = useLoad('scenarios', api.scenarios)
  const titleOf = (ref: string) => sentences.find((item) => item.id === ref)?.text
    ?? listeningExercises.find((item) => item.id === ref)?.title ?? scenarios?.find((item) => item.id === ref)?.title ?? ''
  const max = Math.max(1, ...(progress?.week.map((day) => day.count) ?? []))
  const percent = (value: number | null) => value === null ? 'Not tried yet' : `${value}% average`

  return (
    <div className="page-content">
      <div className="page-heading"><div><h1>Your progress</h1><p>Counted from the practice you finish in this app.</p></div></div>
      {error && <p className="error-text" role="alert">{error}</p>}
      {progress && (
        <>
          <div className="progress-stats stat-grid">
            <article className="stat-card card"><span className="stat-icon"><Flame /></span><div><small>Day streak</small><strong>{progress.streak}</strong></div></article>
            <article className="stat-card card"><span className="stat-icon"><Clock3 /></span><div><small>Time recorded</small><strong>{spokenTime(progress.speaking_seconds)}</strong></div></article>
            <article className="stat-card card"><span className="stat-icon"><Type /></span><div><small>Words used</small><strong>{progress.words.toLocaleString()}</strong></div></article>
            <article className="stat-card card"><span className="stat-icon"><MessageCircle /></span><div><small>Messages to your partner</small><strong>{progress.counts.conversation}</strong></div></article>
          </div>
          <div className="grid-2 progress-panels">
            <section className="card chart-card"><h2>Activities in the last 7 days</h2><div className="bar-chart">{progress.week.map((day) => <div key={day.date}><b>{day.count || ''}</b><span style={{ height: `${(day.count / max) * 75}%` }} /><small>{new Date(`${day.date}T12:00`).toLocaleDateString('en', { weekday: 'short' })}</small></div>)}</div></section>
            <section className="card chart-card">
              <h2>Recent activity</h2>
              <p className="muted">Speaking: {percent(progress.average_scores.speaking)}. Listening: {percent(progress.average_scores.listening)}.</p>
              {progress.recent.length === 0 && <p>Nothing yet. <Link className="inline-link" to="/conversation">Start a conversation</Link></p>}
              {progress.recent.map((item, index) => (
                <div className="activity-row" key={index}>
                  <span className="activity-text"><strong>{kindLabels[item.kind]}</strong><small>{titleOf(item.ref)}</small></span>
                  <span className="activity-side">{item.score !== null && <b>{item.score}%</b>}<small>{new Date(item.created_at).toLocaleString([], { dateStyle: 'medium', timeStyle: 'short' })}</small></span>
                </div>
              ))}
            </section>
          </div>
        </>
      )}
    </div>
  )
}
