import { AudioLines, BookOpen, Brain, Flame, ListChecks, MessageCircle, Mic2, Target } from 'lucide-react'
import { Link } from 'react-router-dom'
import { useLearner } from '../hooks/learnerContext'
import { useLoad } from '../hooks/useLoad'
import { api } from '../services/api'
import { stepTitle } from '../steps'

export function DashboardPage() {
  const { learner, target } = useLearner()
  const { data, error } = useLoad(`${learner.id}:${learner.target_language}`, () =>
    Promise.all([api.progress(learner.id), api.path(learner.id)]))
  const [progress, path] = data ?? [null, null]
  const next = path?.next && path.levels.flatMap((level) => level.units).find((unit) => unit.id === path.next!.unit_id)
  const show = (value: number | undefined) => value ?? '–'

  return (
    <div className="page-content">
      <div className="page-heading">
        <div><h1>Welcome, {learner.name}</h1><p>{learner.goal ? `Your reason for learning ${target.name}: ${learner.goal}` : `Let's practise some ${target.name}.`}</p></div>
      </div>
      {error && <p className="error-text" role="alert">{error}</p>}
      {path && (
        <section className="next-lesson card">
          <span className="language-glyph large" lang={target.code}>{target.glyph}</span>
          <div>
            <h2>{next ? next.title : 'You finished the whole path'}</h2>
            <p>{next ? `Next step: ${stepTitle(path.next!.step)}` : 'Keep it fresh with reviews and AI conversations.'}</p>
          </div>
          {path.review_due > 0 && <Link className="btn btn-secondary" to="/review">Review {path.review_due}</Link>}
          <Link className="btn" to={next ? `/path/${next.id}/${path.next!.step}` : '/conversation'}>{!next ? 'Start talking' : path.units_done || path.next!.step !== 'learn' ? 'Continue' : 'Start learning'}</Link>
        </section>
      )}
      <div className="stat-grid">
        <article className="stat-card card"><span className="stat-icon"><Target /></span><div><small>Today's goal</small><strong>{progress && progress.today_count >= learner.daily_goal ? 'Done' : `${show(progress?.today_count)} of ${learner.daily_goal}`}</strong></div></article>
        <article className="stat-card card"><span className="stat-icon"><Flame /></span><div><small>Day streak</small><strong>{show(progress?.streak)}</strong></div></article>
        <article className="stat-card card"><span className="stat-icon"><BookOpen /></span><div><small>Units done</small><strong>{path ? `${path.units_done} of ${path.units_total}` : '–'}</strong></div></article>
        <article className="stat-card card"><span className="stat-icon"><Brain /></span><div><small>Words and phrases known</small><strong>{show(path?.items_known)}</strong></div></article>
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
