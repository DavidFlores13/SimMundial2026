export type Team = {
  id: number
  name: string
  codigo_pais: string
}

export type Group = {
  id: number
  codigo_grupo: string
  name?: string
  team_ids: number[]
  teams?: Team[]
}

export type Match = {
  id: number
  group_id: number
  home_team_id: number
  away_team_id: number
  home_score?: number
  away_score?: number
}
