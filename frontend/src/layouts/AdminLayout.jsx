import { Link, Outlet, useLocation } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'
import { ADMIN_NAV_ITEMS, APP_NAME } from '../utils/constants'
import { getUserLabel } from '../utils/auth'

export default function AdminLayout() {
  const { user, logout } = useAuth()
  const location = useLocation()
  return (
    <div className="admin-shell app-shell">
      <aside className="sidebar"><Link className="brand" to="/admin/dashboard"><span className="brand-mark">G</span>{APP_NAME}</Link><p className="sidebar-label">Administration</p><nav aria-label="Admin navigation">{ADMIN_NAV_ITEMS.map((item) => <Link className={location.pathname === item.to && item.label === 'Overview' ? 'active' : ''} to={item.to} key={item.label}>{item.label}</Link>)}</nav></aside>
      <div className="admin-main"><header className="admin-topbar"><span className="eyebrow">Control room</span><div className="profile-actions"><span className="avatar admin-avatar">{getUserLabel(user).charAt(0).toUpperCase()}</span><span className="profile-name">{getUserLabel(user)}</span><button className="text-button" onClick={logout}>Log out</button></div></header><main className="page-content"><Outlet /></main></div>
    </div>
  )
}