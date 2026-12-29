import { AudioLines, Flame, Globe2, MessageCircle, Mic2, Target } from 'lucide-react'
import { Link } from 'react-router-dom'
import { useStudent } from '../hooks/studentContext'
import { useLoad } from '../hooks/useLoad'
import { api } from '../services/api'

export function DashboardPage() {
  const student = useStudent()
  const { data, error } = useLoad(String(student.id), () => api.progress(student.id))
  return (
    <div className="page-content">
      <div className="welcome-row"><div><h1>Welcome, {student.name}</h1><p>You are practising for: {student.target_role}</p></div></div>
      {error && <p className="error-text" role="alert">{error}</p>}
      <div className="stat-grid">
        <article className="stat-card card"><span className="stat-icon"><Target /></span><div><small>Activities today</small><strong>{data?.today_count ?? '–'}</strong></div></article>
        <article className="stat-card card"><span className="stat-icon"><Flame /></span><div><small>Day streak</small><strong>{data?.streak ?? '–'}</strong></div></article>
        <article className="stat-card card"><span className="stat-icon"><Mic2 /></span><div><small>Sentences spoken</small><strong>{data?.counts.speaking ?? '–'}</strong></div></article>
        <article className="stat-card card"><span className="stat-icon"><AudioLines /></span><div><small>Listening exercises</small><strong>{data?.counts.listening ?? '–'}</strong></div></article>
      </div>
      <h2 className="section-title">Practise now</h2>
      <div className="quick-grid two">
        <Link className="quick-card card" to="/conversation"><span className="quick-icon purple"><MessageCircle /></span><div><h3>AI conversation</h3><p>Talk through an interview, a trip or a meal.</p></div></Link>
        <Link className="quick-card card" to="/pronunciation"><span className="quick-icon cyan"><Mic2 /></span><div><h3>Imitation studio</h3><p>Repeat a sentence and check each word.</p></div></Link>
        <Link className="quick-card card" to="/accents"><span className="quick-icon blue"><Globe2 /></span><div><h3>Accent explorer</h3><p>Hear one sentence in five accents.</p></div></Link>
        <Link className="quick-card card" to="/listening"><span className="quick-icon purple"><AudioLines /></span><div><h3>Listening lab</h3><p>Listen to a passage and answer questions.</p></div></Link>
      </div>
    </div>
  )
}
