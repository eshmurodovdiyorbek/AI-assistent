import api, { authStorage } from './api'

const authService = {
  register(userData) {
    return api.post('/auth/register', {
      full_name: userData.full_name,
      date_of_birth: userData.date_of_birth,
      phone: userData.phone,
      email: userData.email,
      password: userData.password,
    }, { auth: false })
  },

  verifyPhone(phone, code) {
    return api.post('/auth/verify-phone', { phone, code }, { auth: false })
  },

  resendOtp(phone) {
    return api.post('/auth/resend-otp', { phone }, { auth: false })
  },

  async login(phone, password) {
    const tokens = await api.post('/auth/login', { phone, password }, { auth: false })
    authStorage.setTokens(tokens)
    return tokens
  },

  getProfile() {
    return api.get('/users/me')
  },

  updateProfile(data) {
    return api.patch('/users/me', data)
  },

  async logout() {
    try {
      if (authStorage.getAccessToken()) await api.post('/auth/logout', {})
    } finally {
      authStorage.clearTokens()
    }
  },
}

export default authService
