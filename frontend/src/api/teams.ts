import api from './client'

type TeamPayload = {
  name: string
  codigo_pais: string
}

export const teamsApi = {
  list: () => api.get('/teams').then((res) => res.data),
  create: (payload: TeamPayload) => api.post('/teams', payload).then((res) => res.data),
  update: (teamId: number, payload: Partial<TeamPayload>) => api.put(`/teams/${teamId}`, payload).then((res) => res.data),
  remove: (teamId: number) => api.delete(`/teams/${teamId}`).then((res) => res.data),
}

export default teamsApi
