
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

  // Foydalanuvchi profilini olish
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

  // Ilova ishga tushganda sessiyani tekshirish
  useEffect(() => {
    let active = true

    const initialize = async () => {
      try {
        if (authStorage.isAuthenticated()) {
          const profile = await authService.getProfile()

          if (active) {
            setUser(profile)
          }
        }
      } catch (error) {
        if (error.status === 401 || error.status === 403) {
          authStorage.clearTokens()
        }

        if (active) {
          setAuthError(error.message)
        }
      } finally {
        if (active) {
          setLoading(false)
        }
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

  // Email orqali login
  const login = async (email, password) => {
    setLoading(true)
    setAuthError('')

    try {
      await authService.login(email, password)
      return await refreshUser()
    } catch (error) {
      authStorage.clearTokens()
      setAuthError(error.message)
      throw error
    } finally {
      setLoading(false)
    }
  }

  // Yangi foydalanuvchini ro'yxatdan o'tkazish
  const register = async (userData) => {
    setAuthError('')

    try {
      return await authService.register(userData)
    } catch (error) {
      setAuthError(error.message)
      throw error
    }
  }

  // Email tasdiqlash
  const verifyEmail = async (email, code) => {
    setAuthError('')

    try {
      return await authService.verifyEmail(email, code)
    } catch (error) {
      setAuthError(error.message)
      throw error
    }
  }

  // Emailga OTP kodni qayta yuborish
  const resendOtp = async (email) => {
    setAuthError('')

    try {
      return await authService.resendOtp(email)
    } catch (error) {
      setAuthError(error.message)
      throw error
    }
  }

  // Parolni tiklash uchun kod yuborish
  const forgotPassword = async (email) => {
    setAuthError('')

    try {
      return await authService.forgotPassword(email)
    } catch (error) {
      setAuthError(error.message)
      throw error
    }
  }

  // Yangi parolni o'rnatish
  const resetPassword = async (email, code, newPassword) => {
    setAuthError('')

    try {
      return await authService.resetPassword(
        email,
        code,
        newPassword
      )
    } catch (error) {
      setAuthError(error.message)
      throw error
    }
  }

  const updateUser = (nextUser) => {
    setUser(nextUser)
  }

  // Logout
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

    verifyEmail,
    resendOtp,

    forgotPassword,
    resetPassword,

    refreshUser,
    updateUser,
    logout,
  }

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  )
}

// eslint-disable-next-line react-refresh/only-export-components
export function useAuth() {
  const context = useContext(AuthContext)

  if (!context) {
    throw new Error(
      'useAuth AuthProvider ichida ishlatilishi kerak.'
    )
  }

  return context
}
