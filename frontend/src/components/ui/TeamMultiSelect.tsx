import React from 'react'
import type { Team } from '../../types'

type TeamMultiSelectProps = {
  teams: Team[]
  selectedIds: number[]
  onChange: (ids: number[]) => void
  disabledIds?: number[]
  error?: string
  minSelected?: number
}

export default function TeamMultiSelect({
  teams,
  selectedIds,
  onChange,
  disabledIds = [],
  error,
  minSelected = 2,
}: TeamMultiSelectProps) {
  const disabledSet = new Set(disabledIds)

  const toggle = (id: number) => {
    if (disabledSet.has(id)) return
    onChange(
      selectedIds.includes(id)
        ? selectedIds.filter((selectedId) => selectedId !== id)
        : [...selectedIds, id],
    )
  }

  if (teams.length === 0) {
    return <p className="text-sm text-slate-500">No hay equipos disponibles. Crea equipos primero.</p>
  }

  return (
    <div className="flex flex-col gap-2">
      <div className="flex items-center justify-between text-sm">
        <span className="font-medium text-slate-700">Equipos</span>
        <span className="text-xs text-slate-500">
          {selectedIds.length} seleccionado{selectedIds.length !== 1 ? 's' : ''} (mín. {minSelected})
        </span>
      </div>
      <div className="max-h-56 overflow-y-auto rounded-xl border border-slate-300 bg-slate-50 p-2">
        <div className="grid gap-1 sm:grid-cols-2">
          {teams.map((team) => {
            const isDisabled = disabledSet.has(team.id)
            const isSelected = selectedIds.includes(team.id)
            return (
              <label
                key={team.id}
                className={`flex cursor-pointer items-center gap-3 rounded-lg px-3 py-2 text-sm transition ${
                  isDisabled
                    ? 'cursor-not-allowed opacity-50'
                    : isSelected
                      ? 'bg-emerald-50 text-emerald-900 ring-1 ring-emerald-300'
                      : 'hover:bg-white'
                }`}
              >
                <input
                  type="checkbox"
                  checked={isSelected}
                  disabled={isDisabled}
                  onChange={() => toggle(team.id)}
                  className="h-4 w-4 rounded border-slate-300 text-emerald-600 focus:ring-emerald-500"
                />
                <span className="font-medium">{team.name}</span>
                <span className="ml-auto text-xs uppercase text-slate-500">{team.codigo_pais}</span>
              </label>
            )
          })}
        </div>
      </div>
      {error && <span className="text-xs text-rose-600">{error}</span>}
    </div>
  )
}
