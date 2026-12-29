import {
  BookOpenCheck, ChartNoAxesColumnIncreasing, GraduationCap, LayoutDashboard, Languages, MessageCircle,
  NotebookTabs, Sparkles,
} from 'lucide-react'
import { NavLink, Outlet, useLocation } from 'react-router-dom'
import { useStudent } from '../hooks/useStudent'

const links = [
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/roadmap', label: 'My roadmap', icon: NotebookTabs },
  { to: '/tutor', label: 'AI tutor', icon: MessageCircle },
  { to: '/quiz', label: 'Practice quiz', icon: BookOpenCheck },
  { to: '/progress', label: 'My progress', icon: ChartNoAxesColumnIncreasing },
]

const titles: Record<string, string> = {
  '/dashboard': 'Your learning space',
  '/roadmap': 'Your roadmap',
  '/tutor': 'AI learning partner',
  '/quiz': 'Practice & grow',
  '/progress': 'Your progress',
}

export function AppShell() {
  const { student } = useStudent()
  const location = useLocation()
  const initials = student?.name?.trim().charAt(0).toUpperCase() || 'S'

  return (
    <div className="app-frame">
      <aside className="sidebar">
        <a className="brand" href="/dashboard" aria-label="SkillSprint home">
          <span className="brand-mark"><GraduationCap size={21} /></span>
          <span><span className="brand-name">SkillSprint</span><span className="brand-sub">AI learning studio</span></span>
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
          <p>{titles[location.pathname] || 'SkillSprint AI'}</p>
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
