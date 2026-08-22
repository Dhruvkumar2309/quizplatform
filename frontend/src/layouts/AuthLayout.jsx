import { Outlet } from 'react-router-dom'

export default function AuthLayout() {
  return (
    <main className="auth-shell">
      <div className="auth-brand"><span className="brand-mark">Q</span><span>QuizSphere</span></div>
      <Outlet />
      <p className="auth-footer">Built for curious minds at Gujarat University</p>
    </main>
  )
}