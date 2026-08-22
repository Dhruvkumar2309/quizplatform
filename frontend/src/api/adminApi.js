import apiClient from './axios'

export const getAdminAnalytics = () => apiClient.get('analytics/admin/')