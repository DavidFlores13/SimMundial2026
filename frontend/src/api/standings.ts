import api from './client'

export const standingsApi = {
  groupStandings: (groupId: number) => api.get(`/groups/${groupId}/standings`).then((res) => res.data),
  allStandings: () => api.get('/standings').then((res) => res.data),
  qualified: () => api.get('/classification/qualified').then((res) => res.data),
}

export default standingsApi
