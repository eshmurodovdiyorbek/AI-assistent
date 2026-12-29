import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useState,
} from 'react'

import authService from '../services/authService'
import { authStorage } from '../services/api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)
  const [authError, setAuthError] = useState('')

  const refreshUser = useCallback(async () => {
    if (!authStorage.isAuthenticated()) {
      setUser(null)
      return null
    }
    const profile = await authService.getProfile()
    setUser(profile)
    setAuthError('')
    return profile
  }, [])

  useEffect(() => {
    let active = true

    const initialize = async () => {
      try {
        if (authStorage.isAuthenticated()) {
          const profile = await authService.getProfile()
          if (active) setUser(profile)
        }
      } catch (error) {
        if (error.status === 401 || error.status === 403) authStorage.clearTokens()
        if (active) setAuthError(error.message)
      } finally {
        if (active) setLoading(false)
      }
    }

    const onExpired = () => {
      authStorage.clearTokens()
      setUser(null)
      setAuthError('Sessiya tugadi. Iltimos, qayta kiring.')
    }

    window.addEventListener('diyorbek:auth-expired', onExpired)
    initialize()

    return () => {
      active = false
      window.removeEventListener('diyorbek:auth-expired', onExpired)
    }
  }, [])

  const login = async (phone, password) => {
    setLoading(true)
    setAuthError('')
    try {
      await authService.login(phone, password)
      return await refreshUser()
    } catch (error) {
      authStorage.clearTokens()
      setAuthError(error.message)
      throw error
    } finally {
      setLoading(false)
    }
  }

  const register = async (userData) => {
    setAuthError('')
    try {
      return await authService.register(userData)
    } catch (error) {
      setAuthError(error.message)
      throw error
    }
  }

  const verifyPhone = async (phone, code) => {
    setAuthError('')
    try {
      return await authService.verifyPhone(phone, code)
    } catch (error) {
      setAuthError(error.message)
      throw error
    }
  }

  const resendOtp = (phone) => authService.resendOtp(phone)

  const updateUser = (nextUser) => setUser(nextUser)

 const logout = async () => {
  try {
    await authService.logout()
  } finally {
    authStorage.clearTokens()
    setUser(null)
    setAuthError('')
  }
}

  const value = {
    user,
    loading,
    authError,
    isAuthenticated: Boolean(user),
    login,
    register,
    verifyPhone,
    resendOtp,
    refreshUser,
    updateUser,
    logout,
  }

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

// eslint-disable-next-line react-refresh/only-export-components
export function useAuth() {
  const context = useContext(AuthContext)
  if (!context) throw new Error('useAuth AuthProvider ichida ishlatilishi kerak.')
  return context
}
