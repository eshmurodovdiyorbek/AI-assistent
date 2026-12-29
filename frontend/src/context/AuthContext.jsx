import {
  createContext,
  useContext,
  useState,
  useEffect,
  useCallback,
} from 'react'

import authService from '../services/authService'
import { authStorage } from '../services/api'


const AuthContext = createContext(null)


export function AuthProvider({ children }) {

  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)
  const [authError, setAuthError] = useState(null)


  // 1. Foydalanuvchi profilini olish
  const refreshUser = useCallback(async () => {

    if (!authStorage.isAuthenticated()) {
      setUser(null)
      return null
    }

    try {

      const profile = await authService.getProfile()

      setUser(profile)
      setAuthError(null)

      return profile

    } catch (error) {

      if (error.status === 401 || error.status === 403) {
        authStorage.clearTokens()
        setUser(null)
      }

      setAuthError(error.message)

      throw error
    }

  }, [])


  // 2. Sahifa ochilganda login holatini tekshirish
  useEffect(() => {

    let active = true

    async function initializeAuth() {

      try {

        const profile = await refreshUser()

        if (active) {
          setUser(profile)
        }

      } catch (error) {

        if (active) {
          console.error(
            'Authentication initialization error:',
            error.message
          )
        }

      } finally {

        if (active) {
          setLoading(false)
        }
      }
    }

    initializeAuth()

    return () => {
      active = false
    }

  }, [refreshUser])


  // 3. Login
  const login = async (phone, password) => {

    setLoading(true)
    setAuthError(null)

    try {

      await authService.login(
        phone,
        password
      )

      const profile = await authService.getProfile()

      setUser(profile)

      return profile

    } catch (error) {

      setAuthError(error.message)

      throw error

    } finally {

      setLoading(false)
    }
  }


  // 4. Register
  const register = async (userData) => {

    setAuthError(null)

    try {

      return await authService.register(userData)

    } catch (error) {

      setAuthError(error.message)

      throw error
    }
  }


  // 5. Telefonni tasdiqlash
  const verifyPhone = async (phone, code) => {

    setAuthError(null)

    try {

      return await authService.verifyPhone(
        phone,
        code
      )

    } catch (error) {

      setAuthError(error.message)

      throw error
    }
  }


  // 6. OTP qayta yuborish
  const resendOtp = async (phone) => {

    return await authService.resendOtp(phone)
  }


  // 7. Logout
  const logout = async () => {

    try {

      await authService.logout()

    } finally {

      setUser(null)
      setAuthError(null)
    }
  }


  const value = {
    user,
    loading,
    authError,
    isAuthenticated: Boolean(user),

    login,
    logout,
    register,
    verifyPhone,
    resendOtp,
    refreshUser,
  }


  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  )
}


// Har qanday component ichida AuthContext dan foydalanish
export function useAuth() {

  const context = useContext(AuthContext)

  if (!context) {
    throw new Error(
      'useAuth AuthProvider ichida ishlatilishi kerak.'
    )
  }

  return context
}
