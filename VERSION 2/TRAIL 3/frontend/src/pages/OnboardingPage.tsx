import { ArrowLeft, ArrowRight, Globe2, MessageCircle, Mic2 } from 'lucide-react'
import { useState, type FormEvent } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Brand } from '../components/Brand'
import { useStudentContext } from '../hooks/studentContext'
import { api, errorText } from '../services/api'
import type { Level } from '../types'

const languages = [
  ['en-IN', 'English'], ['hi-IN', 'हिंदी · Hindi'], ['ta-IN', 'தமிழ் · Tamil'], ['te-IN', 'తెలుగు · Telugu'],
  ['kn-IN', 'ಕನ್ನಡ · Kannada'], ['ml-IN', 'മലയാളം · Malayalam'], ['bn-IN', 'বাংলা · Bengali'],
  ['mr-IN', 'मराठी · Marathi'], ['gu-IN', 'ગુજરાતી · Gujarati'], ['pa-IN', 'ਪੰਜਾਬੀ · Punjabi'], ['od-IN', 'ଓଡ଼ିଆ · Odia'],
]

export function OnboardingPage() {
  const navigate = useNavigate()
  const { setStudent, serverError } = useStudentContext()
  const [name, setName] = useState('')
  const [goal, setGoal] = useState('')
  const [level, setLevel] = useState<Level>('beginner')
  const [language, setLanguage] = useState('hi-IN')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError('')
    setLoading(true)
    try {
      setStudent(await api.onboard({
        name: name.trim(), target_role: goal.trim(), daily_minutes: 10, language, experience_level: level,
      }))
      navigate('/dashboard')
    } catch (cause) {
      setError(errorText(cause))
      setLoading(false)
    }
  }

  return (
    <div className="onboarding-wrap">
      <aside className="onboarding-aside">
        <Brand />
        <div className="onboard-promo">
          <h1>Speak with clarity. Understand with confidence.</h1>
          <p>Tell us a little about you, and start your first English conversation.</p>
          <div className="onboard-perk"><MessageCircle size={16} /> A partner who remembers what you said</div>
          <div className="onboard-perk"><Mic2 size={16} /> Speaking practice that shows what to repeat</div>
          <div className="onboard-perk"><Globe2 size={16} /> One sentence, five English accents</div>
        </div>
      </aside>
      <main className="onboard-main">
        <form className="onboard-form" onSubmit={submit}>
          <Link to="/" className="back-link muted"><ArrowLeft size={14} /> Back home</Link>
          <h2>Set up your practice</h2>
          <div className="form-grid">
            <div className="field full"><label htmlFor="name">Your name</label><input id="name" value={name} onChange={(event) => setName(event.target.value)} autoComplete="given-name" maxLength={100} pattern=".*\S.*" required /></div>
            <div className="field full"><label htmlFor="goal">What do you want English for?</label><input id="goal" value={goal} onChange={(event) => setGoal(event.target.value)} placeholder="Job interviews, travel, talking to customers" maxLength={200} pattern=".*\S.*" required /></div>
            <div className="field"><label htmlFor="level">Your English now</label><select id="level" value={level} onChange={(event) => setLevel(event.target.value as Level)}><option value="beginner">Beginner</option><option value="intermediate">I can manage</option><option value="advanced">Comfortable</option></select></div>
            <div className="field"><label htmlFor="language">Explain mistakes in</label><select id="language" value={language} onChange={(event) => setLanguage(event.target.value)}>{languages.map(([code, label]) => <option key={code} value={code}>{label}</option>)}</select></div>
          </div>
          {(error || serverError) && <div className="status-message" role="alert">{error || serverError}</div>}
          <button className="btn" type="submit" disabled={loading}>{loading ? 'Setting up…' : <>Start practising <ArrowRight size={15} /></>}</button>
          <p className="form-footnote">No password needed. This browser remembers your profile.</p>
        </form>
      </main>
    </div>
  )
}
