import apiClient from './axios'

export const getCategories = () => apiClient.get('quizzes/categories/')
export const getQuestions = () => apiClient.get('quizzes/questions/')
export const getAttempts = () => apiClient.get('attempts/')