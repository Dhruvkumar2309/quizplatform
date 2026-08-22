import { createContext, useEffect, useState } from 'react'
import { getCurrentUser, loginUser, logoutUser, registerUser } from '../api/authApi'
import { clearStoredToken, getApiErrorMessage, getStoredToken, storeToken } from '../utils/auth'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [token, setToken] = useState(getStoredToken)
  const [loading, setLoading] = useState(() => Boolean(getStoredToken()))

  const restoreUser = async () => {
    try {
      const response = await getCurrentUser()
      setUser(response.data)
      return response.data
    } catch (error) {
      clearStoredToken()
      setToken(null)
      setUser(null)
      throw error
    }
  }

  useEffect(() => {
    if (!token) return
    const initialize = async () => {
      try {
        await restoreUser()
      } catch {
        // Invalid tokens are cleared by restoreUser.
      } finally {
        setLoading(false)
      }
    }
    initialize()
  }, [token])

  const authenticate = async (action, data) => {
    try {
      const response = await action(data)
      storeToken(response.data.token)
      setToken(response.data.token)
      setUser(response.data.user)
      return response.data.user
    } catch (error) {
      throw new Error(getApiErrorMessage(error, 'Please check your details and try again.'), { cause: error })
    }
  }

  const login = (email, password) => authenticate(loginUser, { email, password })
  const register = (data) => authenticate(registerUser, data)

  const logout = async () => {
    try {
      if (token) await logoutUser()
    } catch {
      // Local credentials still need to be cleared when the session has expired.
    } finally {
      clearStoredToken()
      setToken(null)
      setUser(null)
    }
  }

  const refreshUser = async () => {
    try {
      return await restoreUser()
    } catch (error) {
      throw new Error(getApiErrorMessage(error, 'Your session has expired. Please sign in again.'), { cause: error })
    }
  }

  const value = {
    user,
    token,
    loading,
    isAuthenticated: Boolean(user && token),
    isAdmin: user?.is_staff === true,
    login,
    register,
    logout,
    refreshUser,
  }

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export { AuthContext }