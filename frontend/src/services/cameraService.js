import api from './api'

const cameraService = {
  getAll: () => api.get('/cameras/'),
  create: (data) => api.post('/cameras/', data),
  remove: (id) => api.delete(`/cameras/${id}`),
  startStream: (id) => api.post(`/cameras/${id}/stream/start`, {}),
  getStream: (id) => api.get(`/cameras/${id}/stream`),
  stopStream: (id) => api.post(`/cameras/${id}/stream/stop`, {}),
  getEvents: (id) => api.get(`/cameras/${id}/events`),
  getAllEvents: () => api.get('/cameras/events'),
  analyze: (id, file) => {
    const formData = new FormData()
    formData.append('image', file)
    return api.upload(`/cameras/${id}/analyze`, formData)
  },
}

export default cameraService
