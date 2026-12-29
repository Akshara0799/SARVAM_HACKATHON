import {
  AudioLines, ChartNoAxesColumnIncreasing, LayoutDashboard, ListChecks, MessageCircle, Mic2, RotateCcw, Route,
} from 'lucide-react'
import { useState } from 'react'
import { Navigate, NavLink, Outlet } from 'react-router-dom'
import { useLearnerContext } from '../hooks/learnerContext'
import { api, errorText } from '../services/api'
import { Brand } from './Brand'

const links = [
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/path', label: 'Learning path', icon: Route },
  { to: '/review', label: 'Review', icon: RotateCcw },
  { to: '/conversation', label: 'AI conversation', icon: MessageCircle },
  { to: '/speaking', label: 'Speaking practice', icon: Mic2 },
  { to: '/listening', label: 'Listening practice', icon: AudioLines },
  { to: '/quiz', label: 'Quiz', icon: ListChecks },
  { to: '/progress', label: 'My progress', icon: ChartNoAxesColumnIncreasing },
]

export function AppShell() {
  const { learner, setLearner, languages, languageOf, live, serverError } = useLearnerContext()
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)
  if (!learner) return <Navigate to="/onboarding" replace />

  async function switchLanguage(code: string) {
    if (!learner) return
    setError('')
    setSaving(true)
    try {
      setLearner(await api.updateLearner({ ...learner, target_language: code }))
    } catch (cause) {
      setError(errorText(cause))
    } finally {
      setSaving(false)
    }
  }

  const target = languageOf(learner.target_language)
  return (
    <div className="app-frame">
      <aside className="sidebar">
        <Brand to="/dashboard" />
        <p className="sidebar-label">Learning</p>
        <nav className="nav-list" aria-label="Main navigation">
          {links.map(({ to, label, icon: Icon }) => (
            <NavLink key={to} className={({ isActive }) => `nav-link${isActive ? ' active' : ''}`} to={to}>
              <Icon size={17} strokeWidth={1.8} /><span>{label}</span>
            </NavLink>
          ))}
        </nav>
        <div className="sidebar-bottom">
          <div className="profile-mini">
            <span className="avatar">{learner.name.charAt(0).toUpperCase()}</span>
            <span><strong>{learner.name}</strong><small>Speaks {languageOf(learner.base_language).name}</small></span>
          </div>
        </div>
      </aside>
      <main className="workspace">
        <header className="topbar">
          <label className="language-switch">
            <span className="language-glyph" lang={target.code}>{target.glyph}</span>
            <span>I am learning</span>
            <select value={learner.target_language} disabled={saving || !languages.length}
              onChange={(event) => switchLanguage(event.target.value)}>
              {!languages.length && <option value={target.code}>{target.name}</option>}
              {languages.filter((language) => language.code !== learner.base_language).map((language) => (
                <option key={language.code} value={language.code}>{language.name}</option>
              ))}
            </select>
          </label>
          {live === false && <span className="status-pill">Demo mode: no Sarvam key</span>}
        </header>
        {(error || serverError) && <p className="status-message banner" role="alert">{error || serverError}</p>}
        {/* Changing language resets every page, so nothing from the old language stays on screen. */}
        <Outlet key={`${learner.id}-${learner.target_language}`} />
      </main>
    </div>
  )
}
