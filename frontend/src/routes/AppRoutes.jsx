import { Navigate, Route, Routes } from 'react-router-dom'
import AdminLayout from '../layouts/AdminLayout'
import AuthLayout from '../layouts/AuthLayout'
import PublicLayout from '../layouts/PublicLayout'
import StudentLayout from '../layouts/StudentLayout'
import Login from '../pages/auth/Login'
import Register from '../pages/auth/Register'
import AdminDashboard from '../pages/admin/Dashboard'
import Placeholder from '../pages/common/Placeholder'
import Categories from '../pages/public/Categories'
import Home from '../pages/public/Home'
import HowItWorks from '../pages/public/HowItWorks'
import StudentDashboard from '../pages/student/Dashboard'
import ProtectedRoute from './ProtectedRoute'
import RoleRoute from './RoleRoute'

export default function AppRoutes() {
  return (
    <Routes>
      <Route element={<PublicLayout />}>
        <Route path="/" element={<Home />} />
        <Route path="/categories" element={<Categories />} />
        <Route path="/how-it-works" element={<HowItWorks />} />
      </Route>
      <Route element={<AuthLayout />}>
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
      </Route>
      <Route element={<ProtectedRoute />}>
        <Route element={<RoleRoute />}>
          <Route element={<StudentLayout />}>
            <Route path="/student/dashboard" element={<StudentDashboard />} />
            <Route path="/student/leaderboard" element={<Placeholder title="Leaderboard" />} />
            <Route path="/student/history" element={<Placeholder title="Quiz history" />} />
            <Route path="/student/profile" element={<Placeholder title="Your profile" />} />
          </Route>
        </Route>
        <Route element={<RoleRoute adminOnly />}>
          <Route element={<AdminLayout />}>
            <Route path="/admin/dashboard" element={<AdminDashboard />} />
            <Route path="/admin/students" element={<Placeholder title="Students" eyebrow="Admin workspace" />} />
            <Route path="/admin/categories" element={<Placeholder title="Categories" eyebrow="Admin workspace" />} />
            <Route path="/admin/questions" element={<Placeholder title="Questions" eyebrow="Admin workspace" />} />
            <Route path="/admin/attempts" element={<Placeholder title="Attempts" eyebrow="Admin workspace" />} />
            <Route path="/admin/analytics" element={<Placeholder title="Analytics" eyebrow="Admin workspace" />} />
          </Route>
        </Route>
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}