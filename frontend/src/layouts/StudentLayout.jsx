import { Link, Outlet, useLocation } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'
import { APP_NAME, STUDENT_NAV_ITEMS } from '../utils/constants'
import { getUserLabel } from '../utils/auth'

export default function StudentLayout() {
  const { user, logout } = useAuth()
  const location = useLocation()
  return (
    <div className="app-shell student-shell">
      <header className="topbar">
        <Link className="brand" to="/student/dashboard"><span className="brand-mark">G</span>{APP_NAME}</Link>
        <nav className="top-nav" aria-label="Student navigation">
          {STUDENT_NAV_ITEMS.map((item) => <Link className={location.pathname === item.to ? 'active' : ''} to={item.to} key={item.label}><span>{item.icon}</span>{item.label}</Link>)}
        </nav>
        <div className="profile-actions"><span className="avatar">{getUserLabel(user).charAt(0).toUpperCase()}</span><span className="profile-name">{getUserLabel(user)}</span><button className="text-button" onClick={logout}>Log out</button></div>
      </header>
      <main className="page-content"><Outlet /></main>
    </div>
  )
}