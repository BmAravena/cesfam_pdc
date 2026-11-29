import { Outlet } from 'react-router-dom'

import { PublicNavbar } from '../components/PublicNavbar'
import { SkipLink } from '../components/SkipLink'

const currentYear = new Date().getFullYear()

/** Layout de las vistas públicas: Portal Ciudadano. */
export function PublicLayout() {
  return (
    <div className="flex min-h-screen flex-col">
      <SkipLink />
      <PublicNavbar />

      <main
        id="contenido-principal"
        tabIndex={-1}
        className="flex-1 focus:outline-none"
      >
        <Outlet />
      </main>

      <footer className="border-t border-slate-200 bg-white">
        <div className="mx-auto flex w-full max-w-6xl flex-col gap-2 px-4 py-6 text-sm text-slate-500 sm:flex-row sm:items-center sm:justify-between">
          <p>© {currentYear} CESFAM Padre Las Casas</p>
          <p>Sistema OIRS · Oficina de Informaciones, Reclamos y Sugerencias</p>
        </div>
      </footer>
    </div>
  )
}
