import api from './client'

export const simulationApi = {
  seedTeams: () => api.post('/seed-teams').then((res) => res.data),
  rebuildGroups: () => api.post('/rebuild-groups').then((res) => res.data),
  simulateGroups: () => api.post('/simulation/groups').then((res) => res.data),
}

export default simulationApi
