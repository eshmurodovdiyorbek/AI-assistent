import api from './api'

const calendarService = {
  getAll: () => api.get('/calendar/'),
  create: (data) => api.post('/calendar/', data),
  update: (id, data) => api.patch(`/calendar/${id}`, data),
  remove: (id) => api.delete(`/calendar/${id}`),
  getRange(startDate, endDate) {
    const params = new URLSearchParams({
      start_date: startDate,
      end_date: endDate,
    })
    return api.get(`/calendar/range?${params.toString()}`)
  },
}

export default calendarService
