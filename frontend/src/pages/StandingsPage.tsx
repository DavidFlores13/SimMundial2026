import React from 'react'
import { useQuery } from '@tanstack/react-query'
import standingsApi from '../api/standings'
import PageShell from '../components/ui/PageShell'
import Table from '../components/ui/Table'
import Card from '../components/ui/Card'
import Alert from '../components/ui/Alert'

export default function StandingsPage() {
  const { data: standings = [], isLoading } = useQuery({ queryKey: ['standings'], queryFn: standingsApi.allStandings })
  const { data: qualified = [] } = useQuery({ queryKey: ['qualified'], queryFn: standingsApi.qualified })

  return (
    <PageShell title="Tabla y Clasificación" subtitle="Consulta la clasificación general y los equipos que avanzan.">
      <div className="grid gap-4 lg:grid-cols-[1.2fr_1fr]">
        <Card title="Clasificados">
          {isLoading ? (
            <p className="text-sm text-slate-500">Cargando clasificados...</p>
          ) : qualified.length > 0 ? (
            <ul className="space-y-3">
              {qualified.map((team: any, idx: number) => (
                <li key={`${team.team_name ?? team.name ?? idx}-${team.codigo_grupo ?? team.group ?? idx}`} className="flex items-center gap-3 rounded-2xl bg-slate-50 px-4 py-3 text-sm text-slate-700">
                  <span className="rounded-full bg-blue-600/10 px-2 py-1 text-blue-700">{team.position ?? team.rank ?? idx + 1}</span>
                  <span className="font-semibold text-slate-900">{team.team_name ?? team.name ?? JSON.stringify(team)}</span>
                  <span className="ml-auto rounded-full bg-slate-200 px-2 py-1 text-xs uppercase text-slate-700">{team.codigo_grupo ?? team.group ?? 'N/A'}</span>
                </li>
              ))}
            </ul>
          ) : (
            <Alert variant="warning" title="Sin clasificados todavía">
              Ejecuta la simulación para obtener los equipos que avanzan de cada grupo.
            </Alert>
          )}
        </Card>

        <Card title="Resumen">
          <p className="text-sm text-slate-600">Los equipos clasificados se calculan en función de la tabla de posiciones de cada grupo.</p>
          <div className="mt-4 grid gap-2 text-sm text-slate-700 sm:grid-cols-2">
            <div className="rounded-2xl bg-slate-50 p-3">Total filas: <span className="font-semibold">{standings.length}</span></div>
            <div className="rounded-2xl bg-slate-50 p-3">Clasificados: <span className="font-semibold">{qualified.length}</span></div>
          </div>
        </Card>
      </div>

      <Card title="Tabla de posiciones">
        <Table>
          <thead className="bg-slate-100">
            <tr>
              <th className="p-3 text-left text-sm font-medium uppercase tracking-wide text-slate-500">#</th>
              <th className="p-3 text-left text-sm font-medium uppercase tracking-wide text-slate-500">Equipo</th>
              <th className="p-3 text-left text-sm font-medium uppercase tracking-wide text-slate-500">Grupo</th>
              <th className="p-3 text-left text-sm font-medium uppercase tracking-wide text-slate-500">Pts</th>
              <th className="p-3 text-left text-sm font-medium uppercase tracking-wide text-slate-500">GF</th>
              <th className="p-3 text-left text-sm font-medium uppercase tracking-wide text-slate-500">GC</th>
              <th className="p-3 text-left text-sm font-medium uppercase tracking-wide text-slate-500">GD</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-200">
            {isLoading ? (
              <tr>
                <td colSpan={7} className="p-4 text-sm text-slate-500">Cargando...</td>
              </tr>
            ) : standings.length === 0 ? (
              <tr>
                <td colSpan={7} className="p-4 text-sm text-slate-500">No hay datos de posiciones disponibles.</td>
              </tr>
            ) : (
              standings.map((row: any, idx: number) => (
                <tr key={idx} className="odd:bg-slate-50">
                  <td className="p-3 text-sm text-slate-800">{row.position}</td>
                  <td className="p-3 text-sm text-slate-800">{row.team_name}</td>
                  <td className="p-3 text-sm text-slate-800">{row.codigo_grupo}</td>
                  <td className="p-3 text-sm text-slate-800">{row.points}</td>
                  <td className="p-3 text-sm text-slate-800">{row.goals_for}</td>
                  <td className="p-3 text-sm text-slate-800">{row.goals_against}</td>
                  <td className="p-3 text-sm text-slate-800">{row.goal_difference ?? row.gd}</td>
                </tr>
              ))
            )}
          </tbody>
        </Table>
      </Card>
    </PageShell>
  )
}
