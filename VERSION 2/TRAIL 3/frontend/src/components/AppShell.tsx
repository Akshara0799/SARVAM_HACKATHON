import { AudioLines, ChartNoAxesColumnIncreasing, Globe2, LayoutDashboard, MessageCircle, Mic2 } from 'lucide-react'
import { Navigate, NavLink, Outlet, useLocation } from 'react-router-dom'
import { useStudentContext } from '../hooks/studentContext'
import { Brand } from './Brand'

const links = [
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/accents', label: 'Accent explorer', icon: Globe2 },
  { to: '/conversation', label: 'AI conversations', icon: MessageCircle },
  { to: '/pronunciation', label: 'Imitation studio', icon: Mic2 },
  { to: '/listening', label: 'Listening lab', icon: AudioLines },
  { to: '/progress', label: 'My progress', icon: ChartNoAxesColumnIncreasing },
]

export function AppShell() {
  const { student, live, serverError } = useStudentContext()
  const location = useLocation()
  if (!student) return <Navigate to="/onboarding" replace />

  return (
    <div className="app-frame">
      <aside className="sidebar">
        <Brand />
        <p className="sidebar-label">Practice</p>
        <nav className="nav-list" aria-label="Main navigation">
          {links.map(({ to, label, icon: Icon }) => (
            <NavLink key={to} className={({ isActive }) => `nav-link${isActive ? ' active' : ''}`} to={to}>
              <Icon size={17} strokeWidth={1.8} /><span>{label}</span>
            </NavLink>
          ))}
        </nav>
        <div className="sidebar-bottom">
          <div className="profile-mini">
            <span className="avatar">{student.name.charAt(0).toUpperCase()}</span>
            <span><strong>{student.name}</strong><small>{student.target_role}</small></span>
          </div>
        </div>
      </aside>
      <main className="workspace">
        <header className="topbar">
          <p>{links.find((link) => link.to === location.pathname)?.label ?? 'AccentVerse'}</p>
          {live === false && <span className="status-pill">Demo mode: no Sarvam key</span>}
        </header>
        {serverError && <p className="status-message server-error" role="alert">{serverError}</p>}
        <Outlet />
      </main>
    </div>
  )
}
