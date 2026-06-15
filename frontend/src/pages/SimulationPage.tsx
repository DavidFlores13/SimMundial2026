import React from 'react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import simulationApi from '../api/simulation'
import PageShell from '../components/ui/PageShell'
import Button from '../components/ui/Button'
import Card from '../components/ui/Card'
import Alert from '../components/ui/Alert'

function renderResultContent(data: any) {
  if (data == null) return null
  if (typeof data === 'string') return <p className="text-sm text-slate-700">{data}</p>
  if (Array.isArray(data)) {
    return (
      <ul className="space-y-2 text-sm text-slate-700">
        {data.map((item, idx) => (
          <li key={idx} className="rounded-2xl bg-slate-50 p-3">
            <pre className="whitespace-pre-wrap">{JSON.stringify(item, null, 2)}</pre>
          </li>
        ))}
      </ul>
    )
  }

  const message = data.message ?? data.status ?? null
  return (
    <div className="space-y-3 text-sm text-slate-700">
      {message && <p>{message}</p>}
      <pre className="whitespace-pre-wrap rounded-2xl bg-slate-50 p-3 text-xs text-slate-600">{JSON.stringify(data, null, 2)}</pre>
    </div>
  )
}

export default function SimulationPage() {
  const qc = useQueryClient()
  const seedMutation = useMutation({
    mutationFn: simulationApi.seedTeams,
    onSuccess: () => qc.invalidateQueries(),
  })
  const rebuildMutation = useMutation({
    mutationFn: simulationApi.rebuildGroups,
    onSuccess: () => qc.invalidateQueries(),
  })
  const simulateMutation = useMutation({
    mutationFn: simulationApi.simulateGroups,
    onSuccess: () => qc.invalidateQueries(),
  })

  return (
    <PageShell title="Simulación" subtitle="Ejecuta las acciones necesarias para preparar y simular la fase de grupo.">
      <Card title="Acciones de simulación">
        <div className="grid gap-3 sm:grid-cols-3">
          <Button variant="success" onClick={() => seedMutation.mutate()} disabled={seedMutation.isLoading}>
            Seed teams
          </Button>
          <Button variant="warning" onClick={() => rebuildMutation.mutate()} disabled={rebuildMutation.isLoading}>
            Rebuild groups
          </Button>
          <Button onClick={() => simulateMutation.mutate()} disabled={simulateMutation.isLoading}>
            Simulate groups
          </Button>
        </div>

        <div className="mt-4 space-y-3">
          {seedMutation.isError && <Alert variant="error" title="Seed fallido">No se pudo seedear los equipos. Revisa el servidor y vuelve a intentar.</Alert>}
          {rebuildMutation.isError && <Alert variant="error" title="Rebuild fallido">No se pudo reconstruir los grupos.</Alert>}
          {simulateMutation.isError && <Alert variant="error" title="Simulación fallida">No se pudo simular la fase de grupos.</Alert>}

          {!seedMutation.data && !rebuildMutation.data && !simulateMutation.data && !seedMutation.isError && !rebuildMutation.isError && !simulateMutation.isError && (
            <Alert variant="info" title="Listo para iniciar">
              Utiliza los botones para preparar los equipos, reconstruir los grupos y ejecutar la simulación.
            </Alert>
          )}
        </div>
      </Card>

      <div className="grid gap-4 lg:grid-cols-3">
        {seedMutation.data && (
          <Card title="Seed result">
            {renderResultContent(seedMutation.data)}
          </Card>
        )}
        {rebuildMutation.data && (
          <Card title="Rebuild result">
            {renderResultContent(rebuildMutation.data)}
          </Card>
        )}
        {simulateMutation.data && (
          <Card title="Simulate result">
            {renderResultContent(simulateMutation.data)}
          </Card>
        )}
      </div>
    </PageShell>
  )
}
