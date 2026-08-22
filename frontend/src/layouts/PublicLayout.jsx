import { Link, NavLink, Outlet, useNavigate } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'
import { APP_NAME } from '../utils/constants'
import { getUserLabel } from '../utils/auth'

const publicLinks = [{ label: 'Home', to: '/' }, { label: 'Categories', to: '/categories' }, { label: 'How it works', to: '/how-it-works' }]

export default function PublicLayout() {
  const { user, isAuthenticated, isAdmin, logout } = useAuth()
  const navigate = useNavigate()
  return <div className="public-shell"><header className="public-nav"><Link className="brand" to="/"><span className="brand-mark">Q</span>{APP_NAME}</Link><nav className="public-links" aria-label="Public navigation">{publicLinks.map((item) => <NavLink end={item.to === '/'} to={item.to} key={item.label}>{item.label}</NavLink>)}{isAuthenticated && <NavLink to={isAdmin ? '/admin/dashboard' : '/student/dashboard'}>{isAdmin ? 'Admin dashboard' : 'Dashboard'}</NavLink>}</nav><div className="public-actions">{isAuthenticated ? <><span className="nav-user">{getUserLabel(user)}</span><button className="text-button" onClick={async () => { await logout(); navigate('/') }}>Log out</button></> : <><Link className="nav-login" to="/login">Log in</Link><Link className="small-button" to="/register">Register</Link></>}</div></header><Outlet /><footer className="site-footer"><div><Link className="brand" to="/"><span className="brand-mark">Q</span>{APP_NAME}</Link><p>Test. Learn. Master.</p></div><span>Built for focused learners and curious minds.</span><span>© 2026 QuizSphere</span></footer></div>
}