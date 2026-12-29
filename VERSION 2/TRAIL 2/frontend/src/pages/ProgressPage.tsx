import { Activity, ArrowRight, BookOpenCheck, CalendarDays, CircleHelp, Flame, Target, Trophy } from 'lucide-react'
import { useEffect, useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../services/api'
import type { Progress, Roadmap } from '../types'
import { useStudent } from '../hooks/useStudent'

function localDay(date: Date) {
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`
}

function dayStreak(days: Set<string>) {
  const today = new Date()
  const cursor = new Date(today.getFullYear(), today.getMonth(), today.getDate())
  if (!days.has(localDay(cursor))) cursor.setDate(cursor.getDate() - 1)
  let count = 0
  while (days.has(localDay(cursor))) {
    count += 1
    cursor.setDate(cursor.getDate() - 1)
  }
  return count
}

export function ProgressPage() {
  const { student } = useStudent()
  const [progress, setProgress] = useState<Progress | null>(null)
  const [roadmap, setRoadmap] = useState<Roadmap | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true
    async function load() {
      if (!student) return
      const results = await Promise.allSettled([
        api.progress(student.id),
        student.goal_id ? api.roadmap(student.goal_id) : Promise.reject(new Error('No roadmap yet')),
      ])
      if (!active) return
      const [progressResult, roadmapResult] = results
      if (progressResult.status === 'fulfilled') setProgress(progressResult.value)
      else setError(progressResult.reason instanceof Error ? progressResult.reason.message : 'Could not load your progress.')
      if (roadmapResult.status === 'fulfilled') setRoadmap(roadmapResult.value)
    }
    void load()
    return () => { active = false }
  }, [student])

  const completedDays = useMemo(() => new Set((progress?.lessons || []).flatMap((item) =>
    item.completed && item.completed_at ? [localDay(new Date(item.completed_at))] : [],
  )), [progress])
  const chartDays = useMemo(() => Array.from({ length: 7 }, (_, index) => {
    const day = new Date()
    day.setDate(day.getDate() - (6 - index))
    return { label: day.toLocaleDateString(undefined, { weekday: 'short' }), count: completedDays.has(localDay(day)) ? 1 : 0 }
  }), [completedDays])
  const modules = roadmap?.modules || []
  const allLessons = modules.flatMap((module) => module.lessons)
  const completedSet = new Set((progress?.lessons || []).filter((item) => item.completed).map((item) => item.lesson_id))
  const mastery = progress?.mastery || []
  const answered = mastery.filter((module) => module.percent !== null)
  // Weakest quiz results first, then modules that have not been quizzed yet.
  const exploreNext = [
    ...answered.filter((module) => module.percent! < 80).sort((left, right) => left.percent! - right.percent!),
    ...mastery.filter((module) => module.percent === null),
  ].slice(0, 3)

  return (
    <div className="page-content">
      <div className="page-heading"><div><p className="eyebrow">LOOK HOW FAR YOU’VE COME</p><h1>Your progress, your way</h1><p>Every lesson and every question is a step forward.</p></div><Link className="btn btn-secondary" to="/roadmap"><Target size={15} /> Open roadmap</Link></div>
      {error && <div className="status-message" role="alert">{error}</div>}
      {!student && <div className="status-message" role="alert">Create a learner profile to start tracking progress.</div>}
      <div className="stats-row">
        <div className="stat-card card"><div className="stat-top"><span>Lessons completed</span><span><BookOpenCheck size={15} /></span></div><div className="stat-value">{progress?.completed_lessons ?? '—'}</div><p className="stat-caption">You’re building a real habit</p></div>
        <div className="stat-card card"><div className="stat-top"><span>Learning streak</span><span><Flame size={15} /></span></div><div className="stat-value">{progress ? dayStreak(completedDays) : '—'}<small style={{ marginLeft: 4, fontSize: 11 }}>days</small></div><p className="stat-caption">Keep your rhythm going</p></div>
        <div className="stat-card card"><div className="stat-top"><span>Average quiz score</span><span><Trophy size={15} /></span></div><div className="stat-value">{progress?.average_quiz_score != null ? `${progress.average_quiz_score}%` : '—'}</div><p className="stat-caption">{progress?.quiz_attempts ? `${progress.quiz_attempts} practice attempts` : 'Every try helps you learn'}</p></div>
        <div className="stat-card card"><div className="stat-top"><span>Roadmap progress</span><span><Target size={15} /></span></div><div className="stat-value">{allLessons.length ? `${Math.round(completedSet.size / allLessons.length * 100)}%` : '—'}</div><p className="stat-caption">{allLessons.length ? `${completedSet.size} of ${allLessons.length} lessons` : 'Your path is ready to begin'}</p></div>
      </div>
      <div className="progress-grid">
        <section className="progress-card card"><div className="section-title"><h2><CalendarDays size={15} style={{ verticalAlign: 'middle', marginRight: 7, color: '#746add' }} />Learning activity</h2><span className="module-meta">Last 7 days</span></div><div className="chart-bars">{chartDays.map((day, index) => <div className="chart-col" key={`${day.label}-${index}`}><div className="chart-bar" style={{ height: day.count ? 95 : 8, opacity: day.count ? 1 : .4 }} /><span>{day.label}</span></div>)}</div><p className="muted" style={{ marginTop: 12, fontSize: 9 }}>Days are based on completed lessons saved to your profile.</p></section>
        <section className="progress-card card"><div className="section-title"><h2><Activity size={15} style={{ verticalAlign: 'middle', marginRight: 7, color: '#746add' }} />Topic mastery</h2></div>{answered.length ? <>{answered.map((module) => <div className="mastery-row" key={module.module_id}><div className="mastery-head"><span>{module.title}</span><strong>{module.percent}%</strong></div><div className="mastery-track"><span style={{ width: `${module.percent}%` }} /></div></div>)}<p className="muted" style={{ fontSize: 10 }}>The share of quiz questions you now answer correctly.</p></> : <div className="empty-state"><strong>Take a lesson quiz to see this</strong><p>Open a lesson in your roadmap and choose “Quiz me on this”.</p></div>}</section>
        <section className="progress-card card"><div className="section-title"><h2><CircleHelp size={15} style={{ verticalAlign: 'middle', marginRight: 7, color: '#746add' }} />Topics to explore next</h2></div>{exploreNext.length ? exploreNext.map((module) => <Link className="weak-chip" key={module.module_id} to="/tutor" state={{ lessonTitle: module.title }}>{module.title} <ArrowRight size={12} /></Link>) : <p className="muted" style={{ fontSize: 10, lineHeight: 1.7 }}>Nothing stands out right now. Keep going with your roadmap.</p>}{progress && progress.missed_questions > 0 && <p style={{ marginTop: 12 }}><Link className="btn btn-secondary btn-small" to="/quiz?review">Retry {progress.missed_questions} missed questions</Link></p>}</section>
        <section className="progress-card card"><div className="section-title"><h2><Activity size={15} style={{ verticalAlign: 'middle', marginRight: 7, color: '#746add' }} />Recent activity</h2></div>{progress?.lessons.length ? <div className="activity-log">{[...progress.lessons].filter((item) => item.completed).sort((left, right) => (right.completed_at || '').localeCompare(left.completed_at || '')).slice(0, 5).map((item) => {
          const lesson = allLessons.find((candidate) => candidate.id === item.lesson_id)
          return <div className="log-row" key={item.lesson_id}><span className="activity-icon"><CheckMark /></span><span>{lesson?.title || 'Lesson completed'}<small>{item.completed_at ? new Date(item.completed_at).toLocaleString() : 'Completed'}</small></span></div>
        })}</div> : <div className="empty-state"><strong>Your learning story starts here</strong><p>Finish a lesson to see it in your activity.</p></div>}</section>
      </div>
    </div>
  )
}

function CheckMark() {
  return <BookOpenCheck size={14} />
}
