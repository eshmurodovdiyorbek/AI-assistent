const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL ||
  'http://127.0.0.1:8000/api/v1'
).replace(/\/+$/, '')

const ACCESS_TOKEN_KEY = 'diyorbek_access_token'
const REFRESH_TOKEN_KEY = 'diyorbek_refresh_token'

// Tokenlarni boshqarish
export const authStorage = {
  getAccessToken() {
    return localStorage.getItem(ACCESS_TOKEN_KEY)
  },

  getRefreshToken() {
    return localStorage.getItem(REFRESH_TOKEN_KEY)
  },

  setTokens({ access_token, refresh_token }) {
    if (!access_token || !refresh_token) {
      throw new Error('Access yoki Refresh Token mavjud emas.')
    }

    localStorage.setItem(ACCESS_TOKEN_KEY, access_token)
    localStorage.setItem(REFRESH_TOKEN_KEY, refresh_token)
  },

  clearTokens() {
    localStorage.removeItem(ACCESS_TOKEN_KEY)
    localStorage.removeItem(REFRESH_TOKEN_KEY)
  },

  isAuthenticated() {
    return Boolean(this.getAccessToken())
  },
}


// API xatolari uchun maxsus class
export class ApiError extends Error {
  constructor(message, status, data = null) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.data = data
  }
}


// Bir nechta parallel so'rov bir paytda
// refresh token ishlatib yubormasligi uchun.
let refreshPromise = null


async function refreshAccessToken() {
  if (refreshPromise) {
    return refreshPromise
  }

  refreshPromise = (async () => {
    const refreshToken = authStorage.getRefreshToken()

    if (!refreshToken) {
      authStorage.clearTokens()
      throw new ApiError(
        'Refresh token topilmadi. Qayta login qiling.',
        401
      )
    }

    try {
      const response = await fetch(
        `${API_BASE_URL}/auth/refresh`,
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'Accept': 'application/json',
          },
          body: JSON.stringify({
            refresh_token: refreshToken,
          }),
        }
      )

      const data = await response.json().catch(() => null)

      if (!response.ok) {
        authStorage.clearTokens()

        throw new ApiError(
          data?.detail || 'Tokenni yangilab bo‘lmadi.',
          response.status,
          data
        )
      }

      authStorage.setTokens(data)

      return data.access_token

    } catch (error) {
      if (!(error instanceof ApiError)) {
        throw new ApiError(
          'Server bilan aloqa uzildi.',
          0
        )
      }

      throw error

    } finally {
      refreshPromise = null
    }
  })()

  return refreshPromise
}


// Server javobini o'qish
async function parseResponse(response) {
  if (response.status === 204) {
    return null
  }

  const contentType = response.headers.get('content-type') || ''

  if (contentType.includes('application/json')) {
    return response.json()
  }

  return response.text()
}


// Umumiy API request funksiyasi
async function apiRequest(path, options = {}, retry = true) {
  const {
    auth = true,
    ...fetchOptions
  } = options

  const headers = new Headers(fetchOptions.headers || {})

  headers.set('Accept', 'application/json')

  let body = fetchOptions.body

  if (
    body !== undefined &&
    body !== null &&
    typeof body === 'object' &&
    !(body instanceof FormData) &&
    !(body instanceof Blob)
  ) {
    headers.set('Content-Type', 'application/json')
    body = JSON.stringify(body)
  }

  if (auth) {
    const token = authStorage.getAccessToken()

    if (token) {
      headers.set('Authorization', `Bearer ${token}`)
    }
  }

  let response

  try {
    response = await fetch(
      `${API_BASE_URL}${path}`,
      {
        ...fetchOptions,
        headers,
        body,
      }
    )

  } catch {
    throw new ApiError(
      'Backend server bilan bog‘lanib bo‘lmadi.',
      0
    )
  }

  // Access token muddati tugagan bo'lsa,
  // Refresh Token orqali yangilaymiz.
  if (
    response.status === 401 &&
    auth &&
    retry &&
    authStorage.getRefreshToken() &&
    path !== '/auth/refresh'
  ) {
    await refreshAccessToken()

    return apiRequest(
      path,
      options,
      false
    )
  }

  const data = await parseResponse(response)

  if (!response.ok) {
    const message =
      typeof data?.detail === 'string'
        ? data.detail
        : `Server xatosi: ${response.status}`

    throw new ApiError(
      message,
      response.status,
      data
    )
  }

  return data
}


// Frontend foydalanadigan API metodlari
const api = {
  get(path, options = {}) {
    return apiRequest(path, {
      ...options,
      method: 'GET',
    })
  },

  post(path, body, options = {}) {
    return apiRequest(path, {
      ...options,
      method: 'POST',
      body,
    })
  },

  put(path, body, options = {}) {
    return apiRequest(path, {
      ...options,
      method: 'PUT',
      body,
    })
  },

  patch(path, body, options = {}) {
    return apiRequest(path, {
      ...options,
      method: 'PATCH',
      body,
    })
  },

  delete(path, options = {}) {
    return apiRequest(path, {
      ...options,
      method: 'DELETE',
    })
  },
}

export default api