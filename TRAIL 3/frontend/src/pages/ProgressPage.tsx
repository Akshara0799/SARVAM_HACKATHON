import { Activity, Clock3, Flame, Mic2, MessageCircle, Trophy } from 'lucide-react'

export function ProgressPage() {
  return (
    <div className="page-content">
      <div className="page-heading"><div><p className="eyebrow">YOUR PROGRESS</p><h1>See how far you've come</h1></div><span className="status-pill"><Flame size={14} /> 3 day streak</span></div>
      <div className="progress-stats stat-grid">
        <article className="stat-card card"><span className="stat-icon"><Clock3 /></span><div><small>Speaking minutes</small><strong>42</strong></div></article>
        <article className="stat-card card"><span className="stat-icon"><MessageCircle /></span><div><small>Conversations</small><strong>9</strong></div></article>
        <article className="stat-card card"><span className="stat-icon"><Activity /></span><div><small>Listening completed</small><strong>12</strong></div></article>
        <article className="stat-card card"><span className="stat-icon"><Trophy /></span><div><small>Words practised</small><strong>1,284</strong></div></article>
      </div>
      <div className="grid-2">
        <section className="card chart-card"><h3>Speaking practice</h3><div className="bar-chart">{[35, 48, 32, 68, 54, 82, 71].map((height, index) => <div key={index}><span style={{ height: `${height}%` }} /><small>{['Mon','Tue','Wed','Thu','Fri','Sat','Sun'][index]}</small></div>)}</div></section>
        <section className="card"><h3>Recent activity</h3><div className="activity-row"><span className="activity-icon"><Mic2 size={16} /></span><span><strong>Restaurant ordering practice</strong><small>Today · 8 minutes</small></span></div><div className="activity-row"><span className="activity-icon"><Activity size={16} /></span><span><strong>British accent listening exercise</strong><small>Yesterday · 5 questions</small></span></div><div className="activity-row"><span className="activity-icon"><Trophy size={16} /></span><span><strong>Professional introduction</strong><small>2 days ago · Challenge complete</small></span></div></section>
      </div>
      <p className="sample-note">Progress values in this view are sample data until authenticated activity storage is connected.</p>
    </div>
  )
}
