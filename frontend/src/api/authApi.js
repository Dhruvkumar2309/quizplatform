import apiClient from './axios'

export const registerUser = (data) => apiClient.post('auth/register/', data)
export const loginUser = (data) => apiClient.post('auth/login/', data)
export const logoutUser = () => apiClient.post('auth/logout/')
export const getCurrentUser = () => apiClient.get('auth/me/')