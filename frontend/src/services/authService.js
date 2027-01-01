import api, { authStorage } from './api'

const authService = {
  register(userData) {
    return api.post(
      '/auth/register',
      {
        full_name: userData.full_name,
        date_of_birth: userData.date_of_birth,
        email: userData.email,
        password: userData.password,
      },
      { auth: false }
    )
  },

  verifyEmail(email, code) {
    return api.post(
      '/auth/verify-email',
      { email, code },
      { auth: false }
    )
  },

  resendOtp(email) {
    return api.post(
      '/auth/resend-otp',
      { email },
      { auth: false }
    )
  },

  async login(email, password) {
    const tokens = await api.post(
      '/auth/login',
      { email, password },
      { auth: false }
    )

    authStorage.setTokens(tokens)
    return tokens
  },

  forgotPassword(email) {
    return api.post(
      '/auth/forgot-password',
      { email },
      { auth: false }
    )
  },

  resetPassword(email, code, new_password) {
    return api.post(
      '/auth/reset-password',
      { email, code, new_password },
      { auth: false }
    )
  },

  getProfile() {
    return api.get('/users/me')
  },

  updateProfile(data) {
    return api.patch('/users/me', data)
  },

  async logout() {
    try {
      if (authStorage.getAccessToken()) {
        await api.post('/auth/logout', {})
      }
    } finally {
      authStorage.clearTokens()
    }
  },
}

export default authService