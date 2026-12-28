import { ArrowLeft, ArrowRight, Check, Mic2, Sparkles } from 'lucide-react'
import { useState, type FormEvent } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Brand } from '../components/Brand'
import { api } from '../services/api'
import type { Student } from '../types'
import { useStudent } from '../hooks/useStudent'

const languages = [
  ['en-IN', 'English'], ['hi-IN', 'हिंदी · Hindi'], ['ta-IN', 'தமிழ் · Tamil'], ['te-IN', 'తెలుగు · Telugu'],
  ['kn-IN', 'ಕನ್ನಡ · Kannada'], ['ml-IN', 'മലയാളം · Malayalam'], ['bn-IN', 'বাংলা · Bengali'],
  ['mr-IN', 'मराठी · Marathi'], ['gu-IN', 'ગુજરાતી · Gujarati'], ['pa-IN', 'ਪੰਜਾਬੀ · Punjabi'], ['od-IN', 'ଓଡ଼ିଆ · Odia'],
]

export function OnboardingPage() {
  const navigate = useNavigate()
  const { setStudent } = useStudent()
  const [name, setName] = useState('')
  const [skill, setSkill] = useState('')
  const [goal, setGoal] = useState('')
  const [level, setLevel] = useState('beginner')
  const [language, setLanguage] = useState('en-IN')
  const [minutes, setMinutes] = useState(20)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [createdStudent, setCreatedStudent] = useState<Student | null>(null)

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError('')
    setLoading(true)
    try {
      let student = createdStudent
      if (!student) {
        const profile = await api.onboard({
          name: name.trim(),
          target_role: skill.trim(),
          daily_minutes: minutes,
          language,
          experience_level: level,
        })
        student = { ...profile, goal: goal.trim(), focus: skill.trim() }
        setCreatedStudent(student)
        setStudent(student)
      }
      const roadmap = await api.createRoadmap({
        user_id: student.id,
        goal_title: goal.trim(),
        description: goal.trim(),
        focus: skill.trim(),
      })
      setStudent({ ...student, goal_id: roadmap.goal_id })
      navigate('/dashboard')
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'We could not create your learning path. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="onboarding-wrap">
      <aside className="onboarding-aside">
        <Brand />
        <div className="onboard-promo">
          <p className="eyebrow">YOUR NEXT CHAPTER STARTS HERE</p>
          <h1>Speak with clarity. Understand with confidence.</h1>
          <p>Set a small daily speaking goal and choose the English practice that matters to you.</p>
          <div className="onboard-perk"><Check size={16} /> Clear proficiency and goal preferences</div>
          <div className="onboard-perk"><Mic2 size={16} /> Voice practice and transcript review</div>
          <div className="onboard-perk"><Sparkles size={16} /> Demo mode when no API key is configured</div>
        </div>
      </aside>
      <main className="onboard-main">
        <form className="onboard-form" onSubmit={submit}>
          <Link to="/" className="muted" style={{ display: 'inline-flex', alignItems: 'center', gap: 6, marginBottom: 21, fontSize: 11 }}><ArrowLeft size={14} /> Back home</Link>
          <p className="eyebrow">LET’S MAKE IT PERSONAL</p>
          <h2>What would you like to learn?</h2>
          <p>A few details help us build your first roadmap.</p>
          <div className="form-grid">
            <div className="field full"><label htmlFor="name">What should we call you?</label><input id="name" value={name} onChange={(event) => setName(event.target.value)} placeholder="Your name or nickname" autoComplete="given-name" required /></div>
            <div className="field full"><label htmlFor="skill">Skill or subject</label><input id="skill" value={skill} onChange={(event) => setSkill(event.target.value)} placeholder="e.g. Python, public speaking, photography" required /></div>
            <div className="field full"><label htmlFor="goal">What would you like to achieve?</label><textarea id="goal" value={goal} onChange={(event) => setGoal(event.target.value)} placeholder="e.g. Build my first website, feel confident presenting at work..." required /></div>
            <div className="field"><label htmlFor="level">Starting level</label><select id="level" value={level} onChange={(event) => setLevel(event.target.value)}><option value="beginner">Beginner</option><option value="intermediate">I know a little</option><option value="advanced">Ready to go deeper</option></select></div>
            <div className="field"><label htmlFor="minutes">Daily learning time</label><select id="minutes" value={minutes} onChange={(event) => setMinutes(Number(event.target.value))}><option value={10}>10 minutes</option><option value={20}>20 minutes</option><option value={30}>30 minutes</option><option value={45}>45 minutes</option><option value={60}>1 hour</option></select></div>
            <div className="field full"><label htmlFor="language">Preferred learning language</label><select id="language" value={language} onChange={(event) => setLanguage(event.target.value)}>{languages.map(([code, label]) => <option key={code} value={code}>{label}</option>)}</select></div>
          </div>
          {error && <div className="status-message" role="alert">{error}{createdStudent && <p style={{ marginTop: 8 }}>Your profile is saved. You can retry, or open your dashboard and create your roadmap there.</p>}</div>}
          {createdStudent && error && <button type="button" className="btn btn-secondary" style={{ width: '100%', marginTop: 8 }} onClick={() => navigate('/dashboard')}>Continue to dashboard</button>}
          <button className="btn" type="submit" disabled={loading}>{loading ? 'Creating your learning path…' : <>Create my learning path <ArrowRight size={15} /></>}</button>
          <p className="form-footnote">Your learning profile stays on this device. No password needed.</p>
        </form>
      </main>
    </div>
  )
}
