import React, { useEffect, useMemo, useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import matchesApi from '../api/matches'
import groupsApi from '../api/groups'
import { buildTeamMap, formatTeamLabel, useTeams } from '../hooks/useTeams'
import Button from '../components/ui/Button'
import Card from '../components/ui/Card'
import Input from '../components/ui/Input'
import Modal from '../components/ui/Modal'
import PageShell from '../components/ui/PageShell'
import Table from '../components/ui/Table'
import Alert from '../components/ui/Alert'
import type { Group, Match } from '../types'

export default function MatchesPage() {
  const queryClient = useQueryClient()
  const { data: matches = [], isLoading } = useQuery<Match[]>({ queryKey: ['matches'], queryFn: matchesApi.list })
  const { data: teams = [] } = useTeams()
  const { data: groups = [] } = useQuery<Group[]>({ queryKey: ['groups'], queryFn: groupsApi.list })

  const teamMap = useMemo(() => buildTeamMap(teams), [teams])
  const groupMap = useMemo(() => new Map(groups.map((group) => [group.id, group])), [groups])

  const [selectedMatch, setSelectedMatch] = useState<Match | null>(null)
  const [homeScore, setHomeScore] = useState('')
  const [awayScore, setAwayScore] = useState('')
  const [scoreErrors, setScoreErrors] = useState<{ homeScore?: string; awayScore?: string }>({})
  const [updateError, setUpdateError] = useState('')

  const updateMutation = useMutation({
    mutationFn: ({ id, payload }: { id: number; payload: { home_score?: number; away_score?: number } }) =>
      matchesApi.update(id, payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['matches'] })
      setSelectedMatch(null)
      setScoreErrors({})
      setUpdateError('')
    },
    onError: () => setUpdateError('No se pudo actualizar el partido. Intenta de nuevo.'),
  })

  const deleteMutation = useMutation({
    mutationFn: (id: number) => matchesApi.remove(id),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['matches'] }),
  })

  const getGroupLabel = (groupId: number) => {
    const group = groupMap.get(groupId)
    return group ? `Grupo ${group.codigo_grupo}` : `#${groupId}`
  }

  const handleEdit = (match: Match) => {
    setSelectedMatch(match)
    setHomeScore(match.home_score?.toString() ?? '')
    setAwayScore(match.away_score?.toString() ?? '')
    setScoreErrors({})
    setUpdateError('')
  }

  const handleSaveEdit = () => {
    if (!selectedMatch) return

    const nextErrors: { homeScore?: string; awayScore?: string } = {}
    if (homeScore !== '' && Number.isNaN(Number(homeScore))) nextErrors.homeScore = 'Introduce un número válido.'
    if (awayScore !== '' && Number.isNaN(Number(awayScore))) nextErrors.awayScore = 'Introduce un número válido.'

    if (Object.keys(nextErrors).length) {
      setScoreErrors(nextErrors)
      return
    }

    setScoreErrors({})
    setUpdateError('')
    updateMutation.mutate({
      id: selectedMatch.id,
      payload: {
        home_score: homeScore === '' ? undefined : Number(homeScore),
        away_score: awayScore === '' ? undefined : Number(awayScore),
      },
    })
  }

  const handleDelete = (matchId: number) => {
    if (window.confirm('¿Eliminar este partido?')) {
      deleteMutation.mutate(matchId)
    }
  }

  useEffect(() => {
    if (!selectedMatch) {
      setHomeScore('')
      setAwayScore('')
    }
  }, [selectedMatch])

  const selectedHome = selectedMatch ? teamMap.get(selectedMatch.home_team_id) : undefined
  const selectedAway = selectedMatch ? teamMap.get(selectedMatch.away_team_id) : undefined
  const modalTitle = selectedMatch
    ? `${formatTeamLabel(selectedHome, selectedMatch.home_team_id)} vs ${formatTeamLabel(selectedAway, selectedMatch.away_team_id)}`
    : ''

  return (
    <PageShell title="Partidos" subtitle="Consulta los partidos y actualiza los resultados manualmente.">
      <Card>
        <Table>
          <thead className="bg-slate-100">
            <tr>
              <th className="p-3 text-left text-sm font-medium uppercase tracking-wide text-slate-500">#</th>
              <th className="p-3 text-left text-sm font-medium uppercase tracking-wide text-slate-500">Grupo</th>
              <th className="p-3 text-left text-sm font-medium uppercase tracking-wide text-slate-500">Local</th>
              <th className="p-3 text-left text-sm font-medium uppercase tracking-wide text-slate-500">Visitante</th>
              <th className="p-3 text-left text-sm font-medium uppercase tracking-wide text-slate-500">Resultado</th>
              <th className="p-3 text-left text-sm font-medium uppercase tracking-wide text-slate-500">Acciones</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-200">
            {isLoading ? (
              <tr>
                <td colSpan={6} className="p-4 text-sm text-slate-500">Cargando...</td>
              </tr>
            ) : matches.length === 0 ? (
              <tr>
                <td colSpan={6} className="p-4 text-sm text-slate-500">No hay partidos registrados.</td>
              </tr>
            ) : (
              matches.map((match) => (
                <tr key={match.id} className="odd:bg-slate-50">
                  <td className="p-3 text-sm text-slate-800">{match.id}</td>
                  <td className="p-3 text-sm text-slate-800">{getGroupLabel(match.group_id)}</td>
                  <td className="p-3 text-sm text-slate-800">{formatTeamLabel(teamMap.get(match.home_team_id), match.home_team_id)}</td>
                  <td className="p-3 text-sm text-slate-800">{formatTeamLabel(teamMap.get(match.away_team_id), match.away_team_id)}</td>
                  <td className="p-3 text-sm font-semibold text-slate-800">{match.home_score ?? '-'} - {match.away_score ?? '-'}</td>
                  <td className="p-3 text-sm text-slate-800 space-x-2">
                    <Button variant="secondary" onClick={() => handleEdit(match)}>
                      Editar
                    </Button>
                    <Button variant="danger" onClick={() => handleDelete(match.id)}>
                      Eliminar
                    </Button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </Table>
      </Card>

      <Modal
        title={`Editar partido: ${modalTitle}`}
        isOpen={!!selectedMatch}
        onClose={() => setSelectedMatch(null)}
        footer={
          <div className="flex flex-wrap gap-2 justify-end">
            <Button variant="secondary" onClick={() => setSelectedMatch(null)}>
              Cancelar
            </Button>
            <Button onClick={handleSaveEdit} disabled={updateMutation.isPending}>
              Guardar
            </Button>
          </div>
        }
      >
        <div className="grid gap-4 lg:grid-cols-2">
          <Input
            label={`Goles ${formatTeamLabel(selectedHome, selectedMatch?.home_team_id)}`}
            type="number"
            value={homeScore}
            onChange={(e) => setHomeScore(e.target.value)}
            error={scoreErrors.homeScore}
          />
          <Input
            label={`Goles ${formatTeamLabel(selectedAway, selectedMatch?.away_team_id)}`}
            type="number"
            value={awayScore}
            onChange={(e) => setAwayScore(e.target.value)}
            error={scoreErrors.awayScore}
          />
        </div>
        {updateError && <div className="mt-4"><Alert variant="error">{updateError}</Alert></div>}
      </Modal>
    </PageShell>
  )
}
