import api from './api'

const userService = {
  getMe: () => api.get('/users/me'),
  updateMe: (data) => api.patch('/users/me', data),
  deactivate: () => api.delete('/users/me'),
}

export default userService
