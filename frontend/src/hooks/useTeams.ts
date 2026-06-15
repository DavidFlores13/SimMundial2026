import { useQuery } from '@tanstack/react-query'
import teamsApi from '../api/teams'
import type { Team } from '../types'

export function useTeams() {
  return useQuery<Team[]>({ queryKey: ['teams'], queryFn: teamsApi.list })
}

export function buildTeamMap(teams: Team[]) {
  return new Map(teams.map((team) => [team.id, team]))
}

export function formatTeamLabel(team: Team | undefined, fallbackId?: number) {
  if (team) return `${team.name} (${team.codigo_pais.toUpperCase()})`
  return fallbackId != null ? `Equipo #${fallbackId}` : '—'
}
