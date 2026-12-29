import { ArrowRight, Check, CheckCircle2, Clock3, LoaderCircle, MessageCircle, Play, Sparkles, Trophy, X } from 'lucide-react'
import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { api } from '../services/api'
import type { Lesson, Progress, Roadmap } from '../types'
import { Markdown } from '../components/Markdown'
import { useStudent } from '../hooks/useStudent'

export function RoadmapPage() {
  const { student, setStudent } = useStudent()
  const navigate = useNavigate()
  const [roadmap, setRoadmap] = useState<Roadmap | null>(null)
  const [progress, setProgress] = useState<Progress | null>(null)
  const [selected, setSelected] = useState<Lesson | null>(null)
  const [lessonContent, setLessonContent] = useState<string | null>(null)
  const [loadingLesson, setLoadingLesson] = useState(false)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let active = true
    async function load() {
      setLoading(true)
      setError('')
      if (!student) {
        setError('Set up your learning profile to build a roadmap.')
        setLoading(false)
        return
      }
      try {
        let plan: Roadmap
        if (student.goal_id) {
          plan = await api.roadmap(student.goal_id)
        } else {
          plan = await api.createRoadmap({
            user_id: student.id,
            goal_title: student.goal || student.target_role,
            description: student.goal || '',
            focus: student.focus || student.target_role,
          })
          setStudent({ ...student, goal_id: plan.goal_id })
        }
        const learningProgress = await api.progress(student.id)
        if (active) {
          setRoadmap(plan)
          setProgress(learningProgress)
        }
      } catch (cause) {
        if (active) setError(cause instanceof Error ? cause.message : 'Could not load your learning roadmap.')
      } finally {
        if (active) setLoading(false)
      }
    }
    void load()
    return () => { active = false }
  }, [student, setStudent])

  async function openLesson(lesson: Lesson) {
    setSelected(lesson)
    setLessonContent(null)
    setLoadingLesson(true)
    try {
      const result = await api.lesson(lesson.id)
      setLessonContent(result.content || result.summary || 'Your lesson is ready. Ask the tutor if you would like a deeper explanation.')
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Could not load this lesson.')
      setSelected(null)
    } finally {
      setLoadingLesson(false)
    }
  }

  async function markComplete(lessonId: number) {
    if (!student) return
    setError('')
    try {
      await api.completeLesson(lessonId, student.id)
      const updated = await api.progress(student.id)
      setProgress(updated)
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Could not save lesson progress.')
    }
  }

  const completeSet = new Set((progress?.lessons || []).filter((item) => item.completed).map((item) => item.lesson_id))
  const lessonCount = roadmap?.modules.reduce((count, module) => count + module.lessons.length, 0) || 0

  return (
    <div className="page-content">
      <div className="page-heading"><div><p className="eyebrow">ONE STEP AT A TIME</p><h1>Your learning roadmap</h1><p>A clear path from where you are to where you want to be.</p></div><Link className="btn btn-secondary" to="/tutor"><MessageCircle size={15} /> Ask your tutor</Link></div>
      {error && <div className="status-message" role="alert">{error} {!student && <Link to="/onboarding"> Start here.</Link>}</div>}
      {roadmap && <section className="roadmap-summary card"><div><p className="eyebrow">YOUR PERSONAL PATH</p><h2>{roadmap.title}</h2><p>{student?.focus || student?.target_role} · {student?.experience_level} · {lessonCount} short lessons</p></div><div style={{ display: 'flex', gap: 8 }}><Link className="btn btn-small btn-secondary" to="/tutor"><MessageCircle size={13} /> Practice with tutor</Link><Link className="btn btn-small" to="/quiz"><Trophy size={13} /> Take a quiz</Link></div></section>}
      {loading && <div className="grid-2"><div className="skeleton" /><div className="skeleton" /></div>}
      {!loading && roadmap?.modules.map((module) => {
        const completeCount = module.lessons.filter((lesson) => completeSet.has(lesson.id)).length
        return <section className="roadmap-module card" key={module.id}>
          <div className="roadmap-module-head"><span className={`step-dot ${completeCount === module.lessons.length && module.lessons.length ? 'done' : ''}`}>{completeCount === module.lessons.length && module.lessons.length ? <Check size={15} /> : String(module.position + 1).padStart(2, '0')}</span><div><strong>{module.title}</strong><small>{module.description || 'Build the foundations, one idea at a time.'}</small></div><span className="module-meta">{completeCount}/{module.lessons.length} complete</span></div>
          <div className="lesson-list">{module.lessons.map((lesson) => {
            const complete = completeSet.has(lesson.id)
            return <div className={`lesson-row${complete ? ' complete' : ''}`} key={lesson.id}>
              <button className="lesson-check" type="button" aria-label={complete ? 'Completed lesson' : 'Mark lesson complete'} onClick={() => void markComplete(lesson.id)}>{complete ? <Check size={14} /> : <span style={{ width: 6, height: 6, borderRadius: 99, background: '#c6cada' }} />}</button>
              <div><strong>{lesson.title}</strong><small>{lesson.summary || 'Open the lesson to start learning'}</small></div>
              <span className="module-meta"><Clock3 size={12} style={{ verticalAlign: 'middle', marginRight: 4 }} />{lesson.estimated_minutes} min</span>
              <span className="lesson-actions"><button className="icon-button" type="button" aria-label={`Open ${lesson.title}`} onClick={() => void openLesson(lesson)}><Play size={14} /></button><button className="icon-button" type="button" aria-label={`Ask about ${lesson.title}`} onClick={() => navigate('/tutor', { state: { lessonId: lesson.id, lessonTitle: lesson.title } })}><MessageCircle size={14} /></button></span>
            </div>
          })}</div>
        </section>
      })}
      {!loading && !roadmap && !error && <div className="card empty-state"><Sparkles size={23} /><strong>Your learning path will appear here</strong><p>Complete your onboarding to get a roadmap that fits your goal.</p><Link className="btn" to="/onboarding">Create my roadmap <ArrowRight size={14} /></Link></div>}
      {selected && <div className="lesson-modal-backdrop" role="presentation" onMouseDown={(event) => { if (event.target === event.currentTarget) setSelected(null) }}><article className="lesson-modal card" role="dialog" aria-modal="true" aria-labelledby="lesson-title"><div className="lesson-modal-head"><div><p className="eyebrow">YOUR LESSON · {selected.estimated_minutes} MIN</p><h2 id="lesson-title">{selected.title}</h2></div><button className="icon-button" type="button" aria-label="Close lesson" onClick={() => setSelected(null)}><X size={16} /></button></div>{loadingLesson ? <div className="empty-state"><LoaderCircle size={20} className="spin" />Loading your lesson…</div> : <Markdown text={lessonContent ?? ''} />}<div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', gap: 9, marginTop: 20 }}><Link className="btn btn-secondary btn-small" to="/tutor" state={{ lessonId: selected.id, lessonTitle: selected.title }}><MessageCircle size={13} /> Ask the tutor</Link><Link className="btn btn-secondary btn-small" to={`/quiz?lesson=${selected.id}&topic=${encodeURIComponent(selected.title)}`}><Trophy size={13} /> Quiz me on this</Link><button className="btn btn-small" type="button" onClick={() => { void markComplete(selected.id); setSelected(null) }}><CheckCircle2 size={14} /> Mark complete</button></div></article></div>}
    </div>
  )
}
