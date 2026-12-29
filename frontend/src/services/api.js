const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api/v1'
).replace(/\/$/, '')

const ACCESS_TOKEN_KEY = 'diyorbek_access_token'
const REFRESH_TOKEN_KEY = 'diyorbek_refresh_token'

export class ApiError extends Error {
  constructor(message, status = 0, data = null) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.data = data
  }
}

export const authStorage = {
  getAccessToken: () => localStorage.getItem(ACCESS_TOKEN_KEY),
  getRefreshToken: () => localStorage.getItem(REFRESH_TOKEN_KEY),
  setTokens(tokens) {
    if (!tokens?.access_token || !tokens?.refresh_token) {
      throw new Error('Backend access_token va refresh_token qaytarmadi.')
    }
    localStorage.setItem(ACCESS_TOKEN_KEY, tokens.access_token)
    localStorage.setItem(REFRESH_TOKEN_KEY, tokens.refresh_token)
  },
  clearTokens() {
    localStorage.removeItem(ACCESS_TOKEN_KEY)
    localStorage.removeItem(REFRESH_TOKEN_KEY)
  },
  isAuthenticated: () => Boolean(localStorage.getItem(ACCESS_TOKEN_KEY)),
}

let refreshPromise = null

async function readResponse(response) {
  if (response.status === 204) return null
  const contentType = response.headers.get('content-type') || ''
  if (contentType.includes('application/json')) {
    return response.json()
  }
  return response.text()
}

async function refreshAccessToken() {
  if (refreshPromise) return refreshPromise

  refreshPromise = (async () => {
    const refreshToken = authStorage.getRefreshToken()
    if (!refreshToken) {
      authStorage.clearTokens()
      window.dispatchEvent(new Event('diyorbek:auth-expired'))
      throw new ApiError('Sessiya tugadi. Qayta tizimga kiring.', 401)
    }

    try {
      const response = await fetch(`${API_BASE_URL}/auth/refresh`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
        body: JSON.stringify({ refresh_token: refreshToken }),
      })
      const data = await readResponse(response)

      if (!response.ok) {
        authStorage.clearTokens()
        window.dispatchEvent(new Event('diyorbek:auth-expired'))
        throw new ApiError(data?.detail || 'Sessiyani yangilab bo‘lmadi.', response.status, data)
      }

      authStorage.setTokens(data)
      return data.access_token
    } catch (error) {
      if (!(error instanceof ApiError)) {
        throw new ApiError('Tokenni yangilashda server bilan aloqa uzildi.', 0)
      }
      throw error
    } finally {
      refreshPromise = null
    }
  })()

  return refreshPromise
}

async function request(path, options = {}, canRetry = true) {
  const { auth = true, ...fetchOptions } = options
  const headers = new Headers(fetchOptions.headers || {})
  headers.set('Accept', 'application/json')

  let body = fetchOptions.body
  const isFormData = typeof FormData !== 'undefined' && body instanceof FormData
  const isBlob = typeof Blob !== 'undefined' && body instanceof Blob

  if (body != null && typeof body === 'object' && !isFormData && !isBlob) {
    headers.set('Content-Type', 'application/json')
    body = JSON.stringify(body)
  }

  if (auth) {
    const token = authStorage.getAccessToken()
    if (token) headers.set('Authorization', `Bearer ${token}`)
  }

  let response
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...fetchOptions,
      headers,
      body,
    })
  } catch {
    throw new ApiError('Backend bilan aloqa yo‘q. FastAPI server ishlayotganini tekshiring.', 0)
  }

  if (
    response.status === 401 && auth && canRetry &&
    authStorage.getRefreshToken() && path !== '/auth/refresh'
  ) {
    await refreshAccessToken()
    return request(path, options, false)
  }

  const data = await readResponse(response)
  if (!response.ok) {
    const message = typeof data?.detail === 'string'
      ? data.detail
      : typeof data?.message === 'string'
        ? data.message
        : `Server xatosi: ${response.status}`
    throw new ApiError(message, response.status, data)
  }
  return data
}

const api = {
  get: (path, options = {}) => request(path, { ...options, method: 'GET' }),
  post: (path, body, options = {}) => request(path, { ...options, method: 'POST', body }),
  put: (path, body, options = {}) => request(path, { ...options, method: 'PUT', body }),
  patch: (path, body, options = {}) => request(path, { ...options, method: 'PATCH', body }),
  delete: (path, options = {}) => request(path, { ...options, method: 'DELETE' }),
  upload: (path, formData, options = {}) => request(path, { ...options, method: 'POST', body: formData }),
}

export default api
