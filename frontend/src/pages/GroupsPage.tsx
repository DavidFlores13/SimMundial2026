import React, { useMemo, useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import groupsApi from '../api/groups'
import { useTeams } from '../hooks/useTeams'
import Button from '../components/ui/Button'
import Card from '../components/ui/Card'
import Input from '../components/ui/Input'
import Modal from '../components/ui/Modal'
import PageShell from '../components/ui/PageShell'
import Table from '../components/ui/Table'
import Alert from '../components/ui/Alert'
import TeamMultiSelect from '../components/ui/TeamMultiSelect'
import type { Group } from '../types'

function formatGroupTeams(group: Group) {
  if (group.teams?.length) {
    return group.teams.map((team) => `${team.name} (${team.codigo_pais.toUpperCase()})`).join(', ')
  }
  return group.team_ids.join(', ')
}

export default function GroupsPage() {
  const queryClient = useQueryClient()
  const { data: groups = [], isLoading } = useQuery<Group[]>({ queryKey: ['groups'], queryFn: groupsApi.list })
  const { data: allTeams = [] } = useTeams()

  const [code, setCode] = useState('A')
  const [name, setName] = useState('')
  const [selectedTeamIds, setSelectedTeamIds] = useState<number[]>([])
  const [editGroup, setEditGroup] = useState<Group | null>(null)
  const [editName, setEditName] = useState('')
  const [editSelectedTeamIds, setEditSelectedTeamIds] = useState<number[]>([])
  const [createErrors, setCreateErrors] = useState<{ code?: string; name?: string; teamIds?: string }>({})
  const [modalErrors, setModalErrors] = useState<{ name?: string; teamIds?: string }>({})
  const [formError, setFormError] = useState('')
  const [modalError, setModalError] = useState('')

  const createMutation = useMutation({
    mutationFn: (payload: { codigo_grupo: string; name: string; team_ids: number[] }) => groupsApi.create(payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['groups'] })
      setName('')
      setSelectedTeamIds([])
      setCreateErrors({})
      setFormError('')
      setIsCreateOpen(false)
    },
    onError: () => setFormError('No se pudo crear el grupo. Revisa los datos e intenta nuevamente.'),
  })

  const updateMutation = useMutation({
    mutationFn: ({ id, payload }: { id: number; payload: { name?: string; team_ids?: number[] } }) => groupsApi.update(id, payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['groups'] })
      setEditGroup(null)
      setModalErrors({})
      setModalError('')
    },
    onError: () => setModalError('No se pudo actualizar el grupo. Intenta de nuevo.'),
  })

  const deleteMutation = useMutation({
    mutationFn: (id: number) => groupsApi.remove(id),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['groups'] }),
  })

  const teamsInOtherGroups = useMemo(() => {
    const ids = new Set<number>()
    for (const group of groups) {
      if (editGroup && group.id === editGroup.id) continue
      for (const teamId of group.team_ids) ids.add(teamId)
    }
    return ids
  }, [groups, editGroup])

  const handleCreate = () => {
    const nextErrors: { code?: string; name?: string; teamIds?: string } = {}

    if (!code.trim()) nextErrors.code = 'Código es obligatorio.'
    if (!name.trim()) nextErrors.name = 'Nombre es obligatorio.'
    if (selectedTeamIds.length < 2) nextErrors.teamIds = 'Selecciona al menos 2 equipos.'

    if (Object.keys(nextErrors).length) {
      setCreateErrors(nextErrors)
      return
    }

    setCreateErrors({})
    setFormError('')
    createMutation.mutate({ codigo_grupo: code.trim(), name: name.trim(), team_ids: selectedTeamIds })
  }

  const handleEdit = (group: Group) => {
    setEditGroup(group)
    setEditName(group.name ?? '')
    setEditSelectedTeamIds([...group.team_ids])
    setModalErrors({})
    setModalError('')
  }

  const handleSaveEdit = () => {
    if (!editGroup) return

    const nextErrors: { name?: string; teamIds?: string } = {}

    if (!editName.trim()) nextErrors.name = 'Nombre es obligatorio.'
    if (editSelectedTeamIds.length < 2) nextErrors.teamIds = 'Selecciona al menos 2 equipos.'

    if (Object.keys(nextErrors).length) {
      setModalErrors(nextErrors)
      return
    }

    setModalErrors({})
    setModalError('')
    updateMutation.mutate({ id: editGroup.id, payload: { name: editName.trim(), team_ids: editSelectedTeamIds } })
  }

  const handleDelete = (group: Group) => {
    if (window.confirm(`¿Eliminar el grupo ${group.codigo_grupo}? Esta acción no se puede deshacer.`)) {
      deleteMutation.mutate(group.id)
    }
  }

  const [isCreateOpen, setIsCreateOpen] = useState(false)

  return (
    <PageShell title="Grupos" subtitle="Administra los grupos de la fase de grupos.">
      <Card>
        <div className="mb-6 flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
          <div>
            <h3 className="text-lg font-semibold text-slate-950">Lista de grupos</h3>
            <p className="mt-1 text-sm text-slate-500">Crea y modifica los grupos usados en el simulador.</p>
          </div>
          <Button onClick={() => setIsCreateOpen(true)}>
            + Agregar grupo
          </Button>
        </div>

        <Table>
          <thead className="bg-slate-100">
            <tr>
              <th className="p-3 text-left text-sm font-medium uppercase tracking-wide text-slate-500">#</th>
              <th className="p-3 text-left text-sm font-medium uppercase tracking-wide text-slate-500">Grupo</th>
              <th className="p-3 text-left text-sm font-medium uppercase tracking-wide text-slate-500">Nombre</th>
              <th className="p-3 text-left text-sm font-medium uppercase tracking-wide text-slate-500">Equipos</th>
              <th className="p-3 text-left text-sm font-medium uppercase tracking-wide text-slate-500">Acciones</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-200">
            {isLoading ? (
              <tr>
                <td colSpan={5} className="p-4 text-sm text-slate-500">Cargando...</td>
              </tr>
            ) : groups.length === 0 ? (
              <tr>
                <td colSpan={5} className="p-4 text-sm text-slate-500">No hay grupos registrados. Crea el primero.</td>
              </tr>
            ) : (
              groups.map((group) => (
                <tr key={group.id} className="odd:bg-slate-50">
                  <td className="p-3 text-sm text-slate-800">{group.id}</td>
                  <td className="p-3 text-sm font-semibold text-slate-800">{group.codigo_grupo}</td>
                  <td className="p-3 text-sm text-slate-800">{group.name}</td>
                  <td className="p-3 text-sm text-slate-800">{formatGroupTeams(group)}</td>
                  <td className="p-3 text-sm text-slate-800 space-x-2">
                    <Button variant="secondary" onClick={() => handleEdit(group)}>
                      <span className="text-base">✏️</span>
                      <span>Editar</span>
                    </Button>
                    <Button variant="danger" onClick={() => handleDelete(group)}>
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
        title="Agregar grupo"
        isOpen={isCreateOpen}
        onClose={() => {
          setIsCreateOpen(false)
          setCreateErrors({})
          setFormError('')
          setName('')
          setSelectedTeamIds([])
        }}
        footer={
          <div className="flex flex-wrap gap-2 justify-end">
            <Button variant="secondary" onClick={() => setIsCreateOpen(false)}>
              Cancelar
            </Button>
            <Button onClick={handleCreate} disabled={createMutation.isPending}>
              Crear
            </Button>
          </div>
        }
      >
        <div className="grid gap-4">
          <Input label="Código" value={code} onChange={(e) => setCode(e.target.value)} placeholder="A" error={createErrors.code} />
          <Input label="Nombre" value={name} onChange={(e) => setName(e.target.value)} placeholder="Grupo A" error={createErrors.name} />
          <TeamMultiSelect
            teams={allTeams}
            selectedIds={selectedTeamIds}
            onChange={setSelectedTeamIds}
            disabledIds={[...teamsInOtherGroups]}
            error={createErrors.teamIds}
          />
          {formError && <Alert variant="error">{formError}</Alert>}
        </div>
      </Modal>

      <Modal
        title={`Editar grupo ${editGroup?.codigo_grupo ?? ''}`}
        isOpen={!!editGroup}
        onClose={() => setEditGroup(null)}
        footer={
          <div className="flex flex-wrap gap-2 justify-end">
            <Button variant="secondary" onClick={() => setEditGroup(null)}>
              Cancelar
            </Button>
            <Button onClick={handleSaveEdit} disabled={updateMutation.isPending}>
              Guardar
            </Button>
          </div>
        }
      >
        <div className="grid gap-4">
          <Input label="Nombre" value={editName} onChange={(e) => setEditName(e.target.value)} error={modalErrors.name} />
          <TeamMultiSelect
            teams={allTeams}
            selectedIds={editSelectedTeamIds}
            onChange={setEditSelectedTeamIds}
            disabledIds={[...teamsInOtherGroups]}
            error={modalErrors.teamIds}
          />
          {modalError && <Alert variant="error">{modalError}</Alert>}
        </div>
      </Modal>
    </PageShell>
  )
}
