import React, { useMemo, useState } from 'react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import teamsApi from '../api/teams'
import { useTeams } from '../hooks/useTeams'
import Button from '../components/ui/Button'
import Card from '../components/ui/Card'
import Input from '../components/ui/Input'
import Modal from '../components/ui/Modal'
import PageShell from '../components/ui/PageShell'
import Table from '../components/ui/Table'
import Alert from '../components/ui/Alert'
import type { Team } from '../types'

export default function TeamsPage() {
  const queryClient = useQueryClient()
  const { data: teams = [], isLoading } = useTeams()
  const [editTeam, setEditTeam] = useState<Team | null>(null)
  const [name, setName] = useState('')
  const [code, setCode] = useState('')
  const [editName, setEditName] = useState('')
  const [editCode, setEditCode] = useState('')
  const [validationErrors, setValidationErrors] = useState<{ name?: string; code?: string }>({})
  const [modalErrors, setModalErrors] = useState<{ name?: string; code?: string }>({})
  const [formError, setFormError] = useState('')
  const [modalError, setModalError] = useState('')

  const createMutation = useMutation({
    mutationFn: (payload: { name: string; codigo_pais: string }) => teamsApi.create(payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['teams'] })
      setName('')
      setCode('')
      setValidationErrors({})
      setFormError('')
    },
    onError: () => setFormError('No se pudo crear el equipo. Intenta nuevamente.'),
  })

  const updateMutation = useMutation({
    mutationFn: ({ id, payload }: { id: number; payload: { name?: string; codigo_pais?: string } }) => teamsApi.update(id, payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['teams'] })
      setEditTeam(null)
      setModalErrors({})
      setModalError('')
    },
    onError: () => setModalError('No se pudo actualizar el equipo. Intenta nuevamente.'),
  })

  const deleteMutation = useMutation({
    mutationFn: (id: number) => teamsApi.remove(id),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['teams'] }),
  })

  const handleCreate = () => {
    const nextErrors: { name?: string; code?: string } = {}
    if (!name.trim()) nextErrors.name = 'Nombre es obligatorio.'
    if (!code.trim()) nextErrors.code = 'Código de país es obligatorio.'

    if (Object.keys(nextErrors).length) {
      setValidationErrors(nextErrors)
      return
    }

    setValidationErrors({})
    setFormError('')
    createMutation.mutate({ name: name.trim(), codigo_pais: code.trim() })
  }

  const handleEdit = (team: Team) => {
    setEditTeam(team)
    setEditName(team.name)
    setEditCode(team.codigo_pais)
    setModalErrors({})
    setModalError('')
  }

  const handleSaveEdit = () => {
    if (!editTeam) return

    const nextErrors: { name?: string; code?: string } = {}
    if (!editName.trim()) nextErrors.name = 'Nombre es obligatorio.'
    if (!editCode.trim()) nextErrors.code = 'Código de país es obligatorio.'

    if (Object.keys(nextErrors).length) {
      setModalErrors(nextErrors)
      return
    }

    setModalErrors({})
    setModalError('')
    updateMutation.mutate({ id: editTeam.id, payload: { name: editName.trim(), codigo_pais: editCode.trim() } })
  }

  const handleDelete = (team: Team) => {
    if (window.confirm(`¿Eliminar el equipo ${team.name}? Esta acción no se puede deshacer.`)) {
      deleteMutation.mutate(team.id)
    }
  }

  const [isCreateOpen, setIsCreateOpen] = useState(false)
  const activeButtonsDisabled = createMutation.isPending || updateMutation.isPending || deleteMutation.isPending
  const selectedTeamName = useMemo(() => editTeam?.name ?? '', [editTeam])

  return (
    <PageShell title="Equipos" subtitle="Crea, edita y elimina equipos del simulador.">
      <Card>
        <div className="mb-6 flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
          <div>
            <h3 className="text-lg font-semibold text-slate-950">Lista de equipos</h3>
            <p className="mt-1 text-sm text-slate-500">Administra los equipos que participarán en la simulación.</p>
          </div>
          <Button onClick={() => setIsCreateOpen(true)}>
            + Agregar equipo
          </Button>
        </div>

        <Table>
          <thead className="bg-slate-100">
            <tr>
              <th className="p-3 text-left text-sm font-medium uppercase tracking-wide text-slate-500">#</th>
              <th className="p-3 text-left text-sm font-medium uppercase tracking-wide text-slate-500">Nombre</th>
              <th className="p-3 text-left text-sm font-medium uppercase tracking-wide text-slate-500">Código</th>
              <th className="p-3 text-left text-sm font-medium uppercase tracking-wide text-slate-500">Acciones</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-200">
            {isLoading ? (
              <tr>
                <td colSpan={4} className="p-4 text-sm text-slate-500">Cargando...</td>
              </tr>
            ) : teams.length === 0 ? (
              <tr>
                <td colSpan={4} className="p-4 text-sm text-slate-500">No hay equipos registrados. Agrega el primero.</td>
              </tr>
            ) : (
              teams.map((team) => (
                <tr key={team.id} className="odd:bg-slate-50">
                  <td className="p-3 text-sm text-slate-800">{team.id}</td>
                  <td className="p-3 text-sm text-slate-800">{team.name}</td>
                  <td className="p-3 text-sm uppercase text-slate-800">{team.codigo_pais}</td>
                  <td className="p-3 text-sm text-slate-800 space-x-2">
                    <Button variant="secondary" onClick={() => handleEdit(team)}>
                      <span className="text-base">✏️</span>
                      <span>Editar</span>
                    </Button>
                    <Button variant="danger" onClick={() => handleDelete(team)}>
                      <span className="text-base">🗑️</span>
                      <span>Eliminar</span>
                    </Button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </Table>
      </Card>

      <Modal
        title="Agregar equipo"
        isOpen={isCreateOpen}
        onClose={() => {
          setIsCreateOpen(false)
          setValidationErrors({})
          setFormError('')
        }}
        footer={
          <div className="flex flex-wrap gap-2 justify-end">
            <Button variant="secondary" onClick={() => setIsCreateOpen(false)}>
              Cancelar
            </Button>
            <Button onClick={handleCreate} disabled={createMutation.isPending || activeButtonsDisabled}>
              Crear
            </Button>
          </div>
        }
      >
        <div className="grid gap-4">
          <Input label="Nombre" value={name} onChange={(e) => setName(e.target.value)} placeholder="México" error={validationErrors.name} />
          <Input label="Código país" value={code} onChange={(e) => setCode(e.target.value)} placeholder="mex" helpText="Se normaliza a mayúsculas en el servidor." error={validationErrors.code} />
          {formError && <Alert variant="error">{formError}</Alert>}
        </div>
      </Modal>

      <Modal
        title={`Editar equipo ${selectedTeamName}`}
        isOpen={!!editTeam}
        onClose={() => setEditTeam(null)}
        footer={
          <div className="flex flex-wrap gap-2 justify-end">
            <Button variant="secondary" onClick={() => setEditTeam(null)}>
              Cancelar
            </Button>
            <Button onClick={handleSaveEdit} disabled={activeButtonsDisabled}>
              Guardar
            </Button>
          </div>
        }
      >
        <div className="grid gap-4">
          <Input label="Nombre" value={editName} onChange={(e) => setEditName(e.target.value)} error={modalErrors.name} />
          <Input label="Código país" value={editCode} onChange={(e) => setEditCode(e.target.value)} helpText="Se normaliza a mayúsculas." error={modalErrors.code} />
          {modalError && <Alert variant="error">{modalError}</Alert>}
        </div>
      </Modal>
    </PageShell>
  )
}
