import apiClient from './axios'

export const getAdminDashboard = () => apiClient.get('admin/dashboard/')
export const getAdminStudents = (semester) => apiClient.get('admin/students/', { params: semester ? { semester } : undefined })
export const getAdminStudent = (studentId) => apiClient.get(`admin/students/${studentId}/`)
export const getAdminCategories = () => apiClient.get('admin/categories/')
export const getAdminAttempts = (category) => apiClient.get('admin/attempts/', { params: category ? { category } : undefined })