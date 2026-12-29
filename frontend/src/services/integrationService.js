import api from './api'

const integrationService = {
  getAll: () => api.get('/integrations/'),
  getOne: (platform) => api.get(`/integrations/${platform}`),
  disconnect: (platform) => api.delete(`/integrations/${platform}`),
  connectWithToken(platform, data) {
    return api.post(`/integrations/${platform}/connect`, data)
  },
  async authorizeGmail() {
    const result = await api.get('/integrations/gmail/authorize')
    if (!result?.authorization_url) throw new Error('Google authorization URL qaytmadi.')
    window.location.assign(result.authorization_url)
  },
}

export default integrationService
