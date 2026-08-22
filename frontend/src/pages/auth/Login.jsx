import { useState } from 'react'
import { Link, Navigate, useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../../hooks/useAuth'

export default function Login() {
  const { login, isAuthenticated, isAdmin } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  const [form, setForm] = useState({ email: '', password: '' })
  const [error, setError] = useState(location.state?.message || '')
  const [submitting, setSubmitting] = useState(false)
  if (isAuthenticated) return <Navigate to={isAdmin ? '/admin/dashboard' : '/student/dashboard'} replace />

  const handleSubmit = async (event) => {
    event.preventDefault()
    if (!form.email || !form.password) return setError('Enter your email and password to continue.')
    setError(''); setSubmitting(true)
    try {
      const user = await login(form.email, form.password)
      const fallback = user.is_staff ? '/admin/dashboard' : '/student/dashboard'
      navigate(location.state?.from?.pathname || fallback, { replace: true })
    } catch (submitError) { setError(submitError.message) } finally { setSubmitting(false) }
  }

  return <section className="auth-card"><div className="auth-intro"><span className="kicker">Welcome back</span><h1>Ready for the next question?</h1><p>Sign in to keep learning, track your progress, and master something new.</p></div><form onSubmit={handleSubmit} className="form-stack"><div className="field"><label htmlFor="login-email">Email address</label><input id="login-email" type="email" autoComplete="email" value={form.email} onChange={(event) => setForm({ ...form, email: event.target.value })} placeholder="you@university.edu" /></div><div className="field"><label htmlFor="login-password">Password</label><input id="login-password" type="password" autoComplete="current-password" value={form.password} onChange={(event) => setForm({ ...form, password: event.target.value })} placeholder="Enter your password" /></div>{error && <p className="form-error" role="alert">{error}</p>}<button className="primary-button" disabled={submitting}>{submitting ? 'Signing in...' : 'Sign in'} <span aria-hidden="true">→</span></button></form><p className="auth-switch">New here? <Link to="/register">Create a student account</Link></p></section>
}