import { Activity, ArrowRight, BookOpenCheck, Clock3, Flame, GraduationCap, Target, Trophy } from 'lucide-react'
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../services/api'
import type { Progress, Roadmap } from '../types'
import { useStudent } from '../hooks/useStudent'

function dateLabel(value: string | null) {
  if (!value) return 'Recently'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return 'Recently'
  return date.toLocaleDateString(undefined, { month: 'short', day: 'numeric' })
}

export function DashboardPage() {
  const { student, setStudent } = useStudent()
  const [roadmap, setRoadmap] = useState<Roadmap | null>(null)
  const [progress, setProgress] = useState<Progress | null>(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let active = true
    async function load() {
      if (!student) {
        setLoading(false)
        return
      }
      setLoading(true)
      setError('')
      const roadmapRequest = student.goal_id
        ? api.roadmap(student.goal_id)
        : api.createRoadmap({
          user_id: student.id,
          goal_title: student.goal || student.target_role,
          description: student.goal || '',
          focus: student.focus || student.target_role,
        })
      const results = await Promise.allSettled([roadmapRequest, api.progress(student.id)])
      if (!active) return
      const [roadmapResult, progressResult] = results
      if (roadmapResult.status === 'fulfilled') {
        setRoadmap(roadmapResult.value)
        if (!student.goal_id) setStudent({ ...student, goal_id: roadmapResult.value.goal_id })
      }
      else setError(roadmapResult.reason instanceof Error ? roadmapResult.reason.message : 'Could not load your roadmap.')
      if (progressResult.status === 'fulfilled') setProgress(progressResult.value)
      else setError((previous) => previous || (progressResult.reason instanceof Error ? progressResult.reason.message : 'Could not load your progress.'))
      setLoading(false)
    }
    void load()
    return () => { active = false }
  }, [student, setStudent])

  const modules = roadmap?.modules ?? []
  const allLessons = modules.flatMap((module) => module.lessons)
  const completedIds = new Set((progress?.lessons ?? []).filter((lesson) => lesson.completed).map((lesson) => lesson.lesson_id))
  const latestLessons = [...(progress?.lessons ?? [])]
    .filter((lesson) => lesson.completed)
    .sort((left, right) => (right.completed_at || '').localeCompare(left.completed_at || ''))
    .slice(0, 3)

  return (
    <div className="page-content">
      <div className="page-heading"><div><p className="eyebrow">YOUR NEXT SMALL WIN</p><h1>Good to see you, {student?.name || 'learner'}.</h1><p>Pick up where you left off, or take one small step toward your goal.</p></div><div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>{progress && progress.missed_questions > 0 && <Link className="btn" to="/quiz?review"><Trophy size={15} /> Retry {progress.missed_questions} missed</Link>}<Link className="btn btn-secondary" to="/progress"><Activity size={15} /> View progress</Link></div></div>
      {error && <div className="status-message" role="status">{error}</div>}
      <section className="welcome-banner">
        <div><p className="eyebrow">YOUR LEARNING GOAL</p><h2>{student?.goal || student?.target_role || 'A new skill is waiting'}</h2><p>{student?.focus ? `Building confidence in ${student.focus}, at your pace.` : 'Your personal learning path is ready when you are.'}</p><Link className="btn" to={roadmap ? '/roadmap' : '/onboarding'}>{roadmap ? 'Continue learning' : 'Create your roadmap'} <ArrowRight size={14} /></Link></div>
        <div className="banner-illustration"><GraduationCap size={54} strokeWidth={1.2} /></div>
      </section>
      <div className="stats-row">
        <div className="stat-card card"><div className="stat-top"><span>Lessons completed</span><span><BookOpenCheck size={15} /></span></div><div className="stat-value">{progress?.completed_lessons ?? '—'}</div><p className="stat-caption">Every lesson counts</p></div>
        <div className="stat-card card"><div className="stat-top"><span>Average quiz score</span><span><Trophy size={15} /></span></div><div className="stat-value">{progress?.average_quiz_score != null ? `${progress.average_quiz_score}%` : '—'}</div><p className="stat-caption">{progress?.quiz_attempts ? `${progress.quiz_attempts} practice attempts` : 'Your quiz results will appear here'}</p></div>
        <div className="stat-card card"><div className="stat-top"><span>Daily rhythm</span><span><Clock3 size={15} /></span></div><div className="stat-value">{student?.daily_minutes ?? '—'}<small style={{ fontSize: 11, marginLeft: 4 }}>min</small></div><p className="stat-caption">Your chosen learning time</p></div>
        <div className="stat-card card"><div className="stat-top"><span>Roadmap progress</span><span><Target size={15} /></span></div><div className="stat-value">{allLessons.length ? `${Math.round(completedIds.size / allLessons.length * 100)}%` : '—'}</div><p className="stat-caption">{allLessons.length ? `${completedIds.size} of ${allLessons.length} lessons` : 'Your progress, at a glance'}</p></div>
      </div>
      <div className="grid-2">
        <section className="roadmap-card card">
          <div className="section-title"><h2>Your learning roadmap</h2><Link to="/roadmap">See full path <ArrowRight size={12} /></Link></div>
          {loading ? <div className="skeleton" /> : modules.length ? modules.slice(0, 3).map((module) => <div className="module-row" key={module.id}><span className={`step-dot ${module.lessons.length && module.lessons.every((lesson) => completedIds.has(lesson.id)) ? 'done' : ''}`}>{module.lessons.length && module.lessons.every((lesson) => completedIds.has(lesson.id)) ? <Flame size={13} /> : String(module.position + 1).padStart(2, '0')}</span><div className="module-copy"><strong>{module.title}</strong><p>{module.description || `${module.lessons.length} short lessons`}</p></div><span className="module-meta">{module.lessons.length} lessons</span></div>) : <div className="empty-state"><strong>Your roadmap starts with a goal</strong><p>Tell us what you want to learn and we’ll map out your first steps.</p><Link className="btn btn-small" to="/onboarding">Build my roadmap <ArrowRight size={13} /></Link></div>}
        </section>
        <section className="activity-card card">
          <div className="section-title"><h2>Recent learning</h2><Link to="/progress">See activity</Link></div>
          {latestLessons.length ? latestLessons.map((lesson) => {
            const item = allLessons.find((candidate) => candidate.id === lesson.lesson_id)
            return <div className="activity-row" key={lesson.lesson_id}><span className="activity-icon"><BookOpenCheck size={15} /></span><span><strong>{item?.title || 'Lesson completed'}</strong><small>Completed · {dateLabel(lesson.completed_at)}</small></span></div>
          }) : <div className="empty-state"><strong>Your next win is one lesson away</strong><p>Complete a short lesson to start your activity trail.</p></div>}
        </section>
      </div>
    </div>
  )
}
