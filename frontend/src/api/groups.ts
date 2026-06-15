import api from './client'

export const groupsApi = {
  list: () => api.get('/groups').then((res) => res.data),
  get: (id: number) => api.get(`/groups/${id}`).then((res) => res.data),
  create: (payload: { codigo_grupo: string; name?: string; team_ids: number[] }) =>
    api.post('/groups', payload).then((res) => res.data),
  update: (id: number, payload: { name?: string; team_ids?: number[] }) =>
    api.put(`/groups/${id}`, payload).then((res) => res.data),
  remove: (id: number) => api.delete(`/groups/${id}`).then((res) => res.data),
}

export default groupsApi
