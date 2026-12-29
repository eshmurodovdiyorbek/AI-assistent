
import api, { authStorage } from './api'


const authService = {

  // 1. Yangi foydalanuvchini ro'yxatdan o'tkazish
  async register(userData) {
    return api.post(
      '/auth/register',
      {
        full_name: userData.full_name,
        date_of_birth: userData.date_of_birth,
        phone: userData.phone,
        email: userData.email,
        password: userData.password,
      },
      { auth: false }
    )
  },

  // 2. Telefon raqamini OTP orqali tasdiqlash
  async verifyPhone(phone, code) {
    return api.post(
      '/auth/verify-phone',
      {
        phone,
        code,
      },
      { auth: false }
    )
  },

  // 3. OTP kodni qayta yuborish
  async resendOtp(phone) {
    return api.post(
      '/auth/resend-otp',
      {
        phone,
      },
      { auth: false }
    )
  },

  // 4. Tizimga kirish
  async login(phone, password) {
    const tokens = await api.post(
      '/auth/login',
      {
        phone,
        password,
      },
      { auth: false }
    )

    authStorage.setTokens(tokens)

    return tokens
  },

  // 5. Foydalanuvchi profilini olish
  async getProfile() {
    return api.get('/users/me')
  },

  // 6. Chiqish
  async logout() {
    try {
      if (authStorage.getAccessToken()) {
        await api.post('/auth/logout', {})
      }
    } finally {
      authStorage.clearTokens()
    }
  },

  // 7. Login holatini tekshirish
  isAuthenticated() {
    return authStorage.isAuthenticated()
  },

}

export default authService
