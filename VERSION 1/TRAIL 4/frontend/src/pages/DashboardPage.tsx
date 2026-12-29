import { AudioLines, BookOpen, Flame, ListChecks, MessageCircle, Mic2, Target } from 'lucide-react'
import { Link } from 'react-router-dom'
import { useLearner } from '../hooks/learnerContext'
import { useLoad } from '../hooks/useLoad'
import { api } from '../services/api'

export function DashboardPage() {
  const { learner, target } = useLearner()
  const { data, error } = useLoad(`${learner.id}:${learner.target_language}`, () =>
    Promise.all([api.progress(learner.id), api.course(learner.target_language, learner.base_language)]))
  const [progress, course] = data ?? [null, null]
  const units = course?.units ?? []
  const done = units.filter((unit) => progress?.completed_units.includes(unit.id)).length
  const next = units.find((unit) => !progress?.completed_units.includes(unit.id))
  const show = (value: number | undefined) => value ?? '–'

  return (
    <div className="page-content">
      <div className="page-heading">
        <div><h1>Welcome, {learner.name}</h1><p>{learner.goal ? `Your reason for learning ${target.name}: ${learner.goal}` : `Let's practise some ${target.name}.`}</p></div>
      </div>
      {error && <p className="error-text" role="alert">{error}</p>}
      {units.length > 0 && (
        <section className="next-lesson card">
          <span className="language-glyph large" lang={target.code}>{target.glyph}</span>
          <div>
            <h2>{next ? next.title : 'You finished every lesson'}</h2>
            <p>{next ? next.summary : 'Keep going with an AI conversation, or make a lesson on any topic.'}</p>
          </div>
          <Link className="btn" to={next ? `/learn?unit=${next.id}` : '/conversation'}>{!next ? 'Start talking' : done ? 'Next lesson' : 'Start first lesson'}</Link>
        </section>
      )}
      <div className="stat-grid">
        <article className="stat-card card"><span className="stat-icon"><Target /></span><div><small>Today's goal</small><strong>{progress && progress.today_count >= learner.daily_goal ? 'Done' : `${show(progress?.today_count)} of ${learner.daily_goal}`}</strong></div></article>
        <article className="stat-card card"><span className="stat-icon"><Flame /></span><div><small>Day streak</small><strong>{show(progress?.streak)}</strong></div></article>
        <article className="stat-card card"><span className="stat-icon"><BookOpen /></span><div><small>Lessons done</small><strong>{progress ? `${done} of ${units.length}` : '–'}</strong></div></article>
        <article className="stat-card card"><span className="stat-icon"><Mic2 /></span><div><small>Phrases spoken</small><strong>{show(progress?.counts.speaking)}</strong></div></article>
      </div>
      <h2 className="section-title">Practise {target.name}</h2>
      <div className="quick-grid">
        <Link className="quick-card card" to="/conversation"><span className="quick-icon"><MessageCircle /></span><div><h3>AI conversation</h3><p>Talk through an everyday situation.</p></div></Link>
        <Link className="quick-card card" to="/speaking"><span className="quick-icon"><Mic2 /></span><div><h3>Speaking practice</h3><p>Say a phrase and check each word.</p></div></Link>
        <Link className="quick-card card" to="/listening"><span className="quick-icon"><AudioLines /></span><div><h3>Listening practice</h3><p>Hear a phrase and pick its meaning.</p></div></Link>
        <Link className="quick-card card" to="/quiz"><span className="quick-icon"><ListChecks /></span><div><h3>Quiz</h3><p>Recall how to say what you learned.</p></div></Link>
      </div>
    </div>
  )
}
