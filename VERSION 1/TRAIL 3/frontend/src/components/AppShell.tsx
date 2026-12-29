import {
  AudioLines, ChartNoAxesColumnIncreasing, Globe2, LayoutDashboard, Languages, MessageCircle,
  Mic2, Sparkles,
} from 'lucide-react'
import { NavLink, Outlet, useLocation } from 'react-router-dom'
import { useStudent } from '../hooks/useStudent'

const links = [
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/accents', label: 'Accent explorer', icon: Globe2 },
  { to: '/conversation', label: 'AI conversations', icon: MessageCircle },
  { to: '/pronunciation', label: 'Imitation studio', icon: Mic2 },
  { to: '/listening', label: 'Listening lab', icon: AudioLines },
  { to: '/progress', label: 'My progress', icon: ChartNoAxesColumnIncreasing },
]

const titles: Record<string, string> = {
  '/dashboard': 'Your learning space',
  '/accents': 'Explore English accents',
  '/conversation': 'Conversation partner',
  '/pronunciation': 'Accent imitation studio',
  '/listening': 'Listening lab',
  '/progress': 'Your progress',
}

export function AppShell() {
  const { student } = useStudent()
  const location = useLocation()
  const initials = student?.name?.trim().charAt(0).toUpperCase() || 'S'

  return (
    <div className="app-frame">
      <aside className="sidebar">
        <a className="brand" href="/dashboard" aria-label="AccentVerse home">
          <span className="brand-mark"><AudioLines size={21} /></span>
          <span><span className="brand-name">AccentVerse</span><span className="brand-sub">Speak with confidence</span></span>
        </a>
        <p className="sidebar-label">Learning</p>
        <nav className="nav-list" aria-label="Main navigation">
          {links.map(({ to, label, icon: Icon }) => (
            <NavLink key={to} className={({ isActive }) => `nav-link${isActive ? ' active' : ''}`} to={to}>
              <Icon size={17} strokeWidth={1.8} /><span>{label}</span>
            </NavLink>
          ))}
        </nav>
        <div className="sidebar-bottom">
          <div className="language-pill">
            <Languages size={17} />
            <span>{student?.language || 'en-IN'}<small>Learning language</small></span>
          </div>
          <div className="profile-mini">
            <span className="avatar">{initials}</span>
            <span><strong>{student?.name || 'Learner'}</strong><small>{student?.target_role || 'Your next skill'}</small></span>
          </div>
        </div>
      </aside>
      <main className="workspace">
        <header className="topbar">
          <p>{titles[location.pathname] || 'AccentVerse'}</p>
          <div className="topbar-tools">
            <span className="hero-note"><Sparkles size={14} /> A little progress, every day</span>
            <span className="avatar">{initials}</span>
          </div>
        </header>
        <Outlet />
      </main>
    </div>
  )
}
