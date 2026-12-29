import api from './api'

const noteService = {
  getAll: () => api.get('/notes/'),
  create: (data) => api.post('/notes/', data),
  update: (id, data) => api.patch(`/notes/${id}`, data),
  remove: (id) => api.delete(`/notes/${id}`),
}

export default noteService
