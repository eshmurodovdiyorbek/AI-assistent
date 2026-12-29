import api from './api'

const taskService = {
  getAll: () => api.get('/tasks/'),
  create: (data) => api.post('/tasks/', data),
  update: (id, data) => api.patch(`/tasks/${id}`, data),
  complete: (id) => api.patch(`/tasks/${id}/complete`, {}),
  remove: (id) => api.delete(`/tasks/${id}`),
}

export default taskService
