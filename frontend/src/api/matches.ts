import api from './client'

export const matchesApi = {
  list: () => api.get('/matches').then((res) => res.data),
  get: (id: number) => api.get(`/matches/${id}`).then((res) => res.data),
  create: (payload: any) => api.post('/matches', payload).then((res) => res.data),
  update: (id: number, payload: any) => api.put(`/matches/${id}`, payload).then((res) => res.data),
  remove: (id: number) => api.delete(`/matches/${id}`).then((res) => res.data),
}

export default matchesApi
