import React from 'react'

type PageShellProps = {
  title: string
  subtitle?: string
  children: React.ReactNode
}

export default function PageShell({ title, subtitle, children }: PageShellProps) {
  return (
    <div className="space-y-6">
      <div className="glass-card overflow-hidden rounded-[2rem] border border-white/15 p-6 shadow-2xl shadow-slate-950/20">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <p className="mb-2 inline-flex rounded-full bg-emerald-500/15 px-3 py-1 text-xs font-semibold uppercase tracking-[0.24em] text-emerald-200">Fase de grupos</p>
            <h2 className="text-3xl font-bold text-slate-950 sm:text-4xl">{title}</h2>
            {subtitle && <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-600">{subtitle}</p>}
          </div>
        </div>
      </div>
      {children}
    </div>
  )
}
