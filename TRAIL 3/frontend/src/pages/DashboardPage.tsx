import { Link } from 'react-router-dom'
import { AudioLines, Globe2, Mic2, MessageCircle, Target, Trophy } from 'lucide-react'
import { useStudent } from '../hooks/useStudent'

export function DashboardPage() {
  const { student } = useStudent()
  const name = student?.name || 'Learner'
  return (
    <div className="page-content">
      <div className="welcome-row">
        <div><p className="eyebrow">TODAY'S PRACTICE</p><h1>Welcome back, {name}</h1><p>Choose a short exercise and keep your speaking habit moving.</p></div>
        <span className="streak"><Trophy size={18} /> 3 day streak</span>
      </div>
      <div className="stat-grid">
        <article className="stat-card card"><span className="stat-icon"><Target /></span><div><small>Daily goal</small><strong>{student?.daily_minutes || 10} min</strong></div></article>
        <article className="stat-card card"><span className="stat-icon"><Mic2 /></span><div><small>Practice minutes</small><strong>42 min</strong></div></article>
        <article className="stat-card card"><span className="stat-icon"><Trophy /></span><div><small>Challenges</small><strong>7</strong></div></article>
        <article className="stat-card card"><span className="stat-icon"><AudioLines /></span><div><small>Listening exercises</small><strong>12</strong></div></article>
      </div>
      <h2 className="section-title">Continue practising</h2>
      <div className="quick-grid">
        <Link className="quick-card card" to="/conversation"><span className="quick-icon purple"><MessageCircle /></span><div><h3>AI conversation</h3><p>Practise a real-world scenario.</p></div><span className="start-link">Start →</span></Link>
        <Link className="quick-card card" to="/accents"><span className="quick-icon blue"><Globe2 /></span><div><h3>Accent explorer</h3><p>Compare English accent families.</p></div><span className="start-link">Explore →</span></Link>
        <Link className="quick-card card" to="/pronunciation"><span className="quick-icon cyan"><Mic2 /></span><div><h3>Imitation studio</h3><p>Repeat and compare a sentence.</p></div><span className="start-link">Practice →</span></Link>
      </div>
    </div>
  )
}
