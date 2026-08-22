import { useState } from 'react'
import { Link, Navigate, useNavigate } from 'react-router-dom'
import { useAuth } from '../../hooks/useAuth'

const initialForm = { email: '', password: '', confirmPassword: '', first_name: '', last_name: '', enrollment_id: '', semester: '' }

export default function Register() {
  const { register, isAuthenticated } = useAuth()
  const navigate = useNavigate()
  const [form, setForm] = useState(initialForm)
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)
  if (isAuthenticated) return <Navigate to="/student/dashboard" replace />

  const update = (event) => setForm({ ...form, [event.target.name]: event.target.value })
  const handleSubmit = async (event) => {
    event.preventDefault()
    if (!form.email || !form.password || !form.first_name || !form.last_name || !form.enrollment_id || !form.semester) return setError('Complete all fields to create your account.')
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.email)) return setError('Enter a valid email address.')
    if (form.password.length < 8) return setError('Password must be at least 8 characters.')
    if (form.password !== form.confirmPassword) return setError('Passwords do not match.')
    if (!/^\d+$/.test(form.semester)) return setError('Semester must be a number.')
    setError(''); setSubmitting(true)
    try { await register({ email: form.email, password: form.password, first_name: form.first_name, last_name: form.last_name, enrollment_id: form.enrollment_id, semester: Number(form.semester) }); navigate('/student/dashboard', { replace: true }) } catch (submitError) { setError(submitError.message) } finally { setSubmitting(false) }
  }

  return <section className="auth-card register-card"><div className="auth-intro"><span className="kicker">Join the classroom</span><h1>Your next milestone starts here.</h1><p>Create your student profile and make every quiz attempt count.</p></div><form onSubmit={handleSubmit} className="form-stack"><div className="form-grid"><div className="field"><label htmlFor="first_name">First name</label><input id="first_name" name="first_name" value={form.first_name} onChange={update} /></div><div className="field"><label htmlFor="last_name">Last name</label><input id="last_name" name="last_name" value={form.last_name} onChange={update} /></div></div><div className="field"><label htmlFor="register-email">Email address</label><input id="register-email" name="email" type="email" autoComplete="email" value={form.email} onChange={update} /></div><div className="form-grid"><div className="field"><label htmlFor="enrollment_id">Enrollment ID</label><input id="enrollment_id" name="enrollment_id" value={form.enrollment_id} onChange={update} /></div><div className="field"><label htmlFor="semester">Semester</label><input id="semester" name="semester" inputMode="numeric" value={form.semester} onChange={update} /></div></div><div className="form-grid"><div className="field"><label htmlFor="register-password">Password</label><input id="register-password" name="password" type="password" autoComplete="new-password" value={form.password} onChange={update} /></div><div className="field"><label htmlFor="confirmPassword">Confirm password</label><input id="confirmPassword" name="confirmPassword" type="password" autoComplete="new-password" value={form.confirmPassword} onChange={update} /></div></div>{error && <p className="form-error" role="alert">{error}</p>}<button className="primary-button" disabled={submitting}>{submitting ? 'Creating account...' : 'Create student account'} <span aria-hidden="true">→</span></button></form><p className="auth-switch">Already registered? <Link to="/login">Sign in instead</Link></p></section>
}