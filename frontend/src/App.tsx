import React from 'react'
import { Routes, Route, NavLink } from 'react-router-dom'
import TeamsPage from './pages/TeamsPage'
import GroupsPage from './pages/GroupsPage'
import MatchesPage from './pages/MatchesPage'
import SimulationPage from './pages/SimulationPage'
import StandingsPage from './pages/StandingsPage'

const navItems = [
  { path: '/teams', label: 'Equipos' },
  { path: '/groups', label: 'Grupos' },
  { path: '/matches', label: 'Partidos' },
  { path: '/simulation', label: 'Simulación' },
  { path: '/standings', label: 'Tabla' },
]

export default function App() {
  return (
    <div className="min-h-screen text-slate-900">
      <header className="bg-slate-950/95 text-white shadow-2xl shadow-slate-900/10 backdrop-blur-xl">
        <div className="container mx-auto flex flex-col gap-6 px-6 py-6 lg:flex-row lg:items-center lg:justify-between">
          <div className="max-w-2xl">
            <p className="mb-3 inline-flex rounded-full bg-emerald-500/15 px-3 py-1 text-sm font-semibold uppercase tracking-[0.24em] text-emerald-200">Simulación oficial</p>
            <h1 className="text-4xl font-extrabold tracking-tight sm:text-5xl">SimMundial 2026</h1>
            <p className="mt-4 max-w-xl text-sm leading-7 text-slate-300 sm:text-base">
              Gestiona equipos, configura grupos y simula la fase de grupos con resultados reales. Más realismo y mejor control para tu torneo.
            </p>
          </div>

          <nav className="grid gap-2 sm:grid-cols-2 lg:grid-cols-5">
            {navItems.map((item) => (
              <NavLink
                key={item.path}
                to={item.path}
                className={({ isActive }) =>
                  `rounded-2xl border px-4 py-3 text-center text-sm font-medium transition ${
                    isActive
                      ? 'border-emerald-400 bg-emerald-500 text-white shadow-lg shadow-emerald-500/10'
                      : 'border-slate-700/40 bg-slate-900/70 text-slate-200 hover:border-emerald-400/70 hover:bg-slate-800'
                  }`
                }
              >
                {item.label}
              </NavLink>
            ))}
          </nav>
        </div>
      </header>

      <main className="container mx-auto px-4 py-8">
        <Routes>
          <Route path="/" element={<TeamsPage />} />
          <Route path="/teams" element={<TeamsPage />} />
          <Route path="/groups" element={<GroupsPage />} />
          <Route path="/matches" element={<MatchesPage />} />
          <Route path="/simulation" element={<SimulationPage />} />
          <Route path="/standings" element={<StandingsPage />} />
        </Routes>
      </main>
    </div>
  )
}
