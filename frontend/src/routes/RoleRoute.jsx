import { Navigate, Outlet } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'

export default function RoleRoute({ adminOnly = false }) {
  const { isAdmin } = useAuth()
  const allowed = adminOnly ? isAdmin : !isAdmin
  return allowed ? <Outlet /> : <Navigate to={isAdmin ? '/admin/dashboard' : '/student/dashboard'} replace />
}