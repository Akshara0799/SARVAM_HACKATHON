import { ArrowLeft, ArrowRight, BookOpen, MessageCircle, Mic2 } from 'lucide-react'
import { useState, type FormEvent } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Brand } from '../components/Brand'
import { EnterDeviceCode } from '../components/DeviceCode'
import { LanguagePicker } from '../components/LanguagePicker'
import { useLearnerContext } from '../hooks/learnerContext'
import { api, errorText } from '../services/api'
import type { Level } from '../types'

export function OnboardingPage() {
  const navigate = useNavigate()
  const { setLearner, languages, languageOf, serverError } = useLearnerContext()
  const [name, setName] = useState('')
  const [base, setBase] = useState('en-IN')
  const [target, setTarget] = useState('')
  const [level, setLevel] = useState<Level>('beginner')
  const [dailyGoal, setDailyGoal] = useState(3)
  const [goal, setGoal] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  function changeBase(code: string) {
    setBase(code)
    if (code === target) setTarget('')
  }

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!target) {
      setError('Choose the language you want to learn.')
      return
    }
    setError('')
    setLoading(true)
    try {
      setLearner(await api.createLearner({
        name: name.trim(), base_language: base, target_language: target, level, goal: goal.trim(), daily_goal: dailyGoal,
      }))
      navigate('/path')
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
          <h1>Your first phrase is a minute away.</h1>
          <p>Tell us which language you speak and which one you want to learn.</p>
          <div className="onboard-perk"><BookOpen size={16} /> Short lessons with audio</div>
          <div className="onboard-perk"><Mic2 size={16} /> Speaking practice that shows what to fix</div>
          <div className="onboard-perk"><MessageCircle size={16} /> An AI partner to talk with</div>
        </div>
      </aside>
      <main className="onboard-main">
        <div className="onboard-column">
        <form className="onboard-form" onSubmit={submit}>
          <Link to="/" className="back-link"><ArrowLeft size={14} /> Back home</Link>
          <h2>What would you like to learn?</h2>
          <div className="form-grid">
            <div className="field"><label htmlFor="name">Your name</label><input id="name" value={name} onChange={(event) => setName(event.target.value)} autoComplete="given-name" maxLength={100} pattern=".*\S.*" required /></div>
            <div className="field"><label htmlFor="base">I speak</label><select id="base" value={base} onChange={(event) => changeBase(event.target.value)}>{languages.map((language) => <option key={language.code} value={language.code}>{language.name}{language.native !== language.name && ` (${language.native})`}</option>)}</select></div>
            <div className="field full"><span className="field-label">I want to learn</span><LanguagePicker languages={languages} value={target} exclude={base} onChange={(code) => { setTarget(code); setError('') }} /></div>
            <div className="field"><label htmlFor="level">My level</label><select id="level" value={level} onChange={(event) => setLevel(event.target.value as Level)}><option value="beginner">Beginner</option><option value="intermediate">I know a little</option><option value="advanced">I can hold a conversation</option></select></div>
            <div className="field"><label htmlFor="daily">Daily goal</label><select id="daily" value={dailyGoal} onChange={(event) => setDailyGoal(Number(event.target.value))}><option value={1}>1 activity</option><option value={3}>3 activities</option><option value={5}>5 activities</option><option value={10}>10 activities</option></select></div>
            <div className="field full"><label htmlFor="goal">Why are you learning? (optional)</label><input id="goal" value={goal} onChange={(event) => setGoal(event.target.value)} maxLength={300} placeholder="To talk with my grandparents" /></div>
          </div>
          {(error || serverError) && <div className="status-message" role="alert">{error || serverError}</div>}
          <button className="btn" type="submit" disabled={loading || !languages.length}>{loading ? 'Setting up…' : <>{target ? `Start learning ${languageOf(target).name}` : 'Start learning'} <ArrowRight size={15} /></>}</button>
          <p className="form-footnote">No password needed. This browser remembers your profile.</p>
        </form>
        <EnterDeviceCode onOpen={(learner) => { setLearner(learner); navigate('/dashboard') }} />
        </div>
      </main>
    </div>
  )
}
