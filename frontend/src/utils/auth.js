export const AUTH_TOKEN_KEY = 'quiz_auth_token'

export const getStoredToken = () => localStorage.getItem(AUTH_TOKEN_KEY)
export const storeToken = (token) => localStorage.setItem(AUTH_TOKEN_KEY, token)
export const clearStoredToken = () => localStorage.removeItem(AUTH_TOKEN_KEY)

export const getUserLabel = (user) => {
  const name = [user?.first_name, user?.last_name].filter(Boolean).join(' ')
  return name || user?.email || user?.username || 'Student'
}

export const getApiErrorMessage = (error, fallback = 'Something went wrong. Please try again.') => {
  if (!error?.response) return 'Unable to reach the server. Check your connection and try again.'
  const data = error.response.data
  if (typeof data?.detail === 'string') return data.detail
  if (typeof data === 'object') {
    const firstError = Object.values(data).flat().find((message) => typeof message === 'string')
    if (firstError) return firstError
  }
  return fallback
}