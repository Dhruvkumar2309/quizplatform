import apiClient from './axios'

export const getCategories = () => apiClient.get('categories/')
export const getCategory = (categoryId) => apiClient.get(`categories/${categoryId}/`)
export const getQuestions = (categoryId) => apiClient.get('categories/questions/', { params: categoryId ? { category: categoryId } : undefined })
export const startQuiz = (categoryIds, questionCount) => apiClient.post('quizzes/start/', { category_ids: categoryIds, question_count: questionCount })
export const getAttempt = (attemptId) => apiClient.get(`quizzes/attempts/${attemptId}/`)
export const submitAnswer = (attemptId, questionId, optionId) => apiClient.post(`quizzes/attempts/${attemptId}/answer/${questionId}/`, { option_id: optionId })
export const completeAttempt = (attemptId) => apiClient.post(`quizzes/attempts/${attemptId}/complete/`)
export const abandonAttempt = (attemptId) => apiClient.post(`quizzes/attempts/${attemptId}/abandon/`)