import { useEffect, useRef, useState } from 'react'
import { Link, NavLink, useLocation } from 'react-router-dom'

import { ESTABLECIMIENTOS_PUBLICOS } from '../data/establecimientos'

const navLinkClass = ({ isActive }: { isActive: boolean }) =>
  [
    'rounded-lg px-2.5 py-2 text-[13px] font-medium transition-colors',
    isActive
      ? 'bg-brand-50 text-brand-700'
      : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900',
  ].join(' ')

const mobileLinkClass = ({ isActive }: { isActive: boolean }) =>
  [
    'block rounded-lg px-3 py-2.5 text-sm font-medium transition-colors',
    isActive
      ? 'bg-brand-50 text-brand-700'
      : 'text-slate-700 hover:bg-slate-100 hover:text-slate-900',
  ].join(' ')

export function PublicNavbar() {
  const [menuAbierto, setMenuAbierto] = useState(false)
  const [dropdownAbierto, setDropdownAbierto] = useState(false)
  const dropdownRef = useRef<HTMLDivElement>(null)
  const { pathname } = useLocation()

  const enEstablecimientos = pathname.startsWith('/establecimientos')

  // Cierra el dropdown con clic fuera o con la tecla Escape.
  useEffect(() => {
    if (!dropdownAbierto) return

    function handlePointerDown(event: MouseEvent) {
      if (!dropdownRef.current?.contains(event.target as Node)) {
        setDropdownAbierto(false)
      }
    }

    function handleKeyDown(event: KeyboardEvent) {
      if (event.key === 'Escape') setDropdownAbierto(false)
    }

    document.addEventListener('mousedown', handlePointerDown)
    document.addEventListener('keydown', handleKeyDown)

    return () => {
      document.removeEventListener('mousedown', handlePointerDown)
      document.removeEventListener('keydown', handleKeyDown)
    }
  }, [dropdownAbierto])

  return (
    <header className="sticky top-0 z-40 border-b border-slate-200 bg-white/95 backdrop-blur">
      <div className="mx-auto flex h-16 w-full max-w-7xl items-center justify-between gap-4 px-4">
        <Link to="/" className="flex shrink-0 items-center gap-3">
          <img
            src="/images/logo cesfam.jpg"
            alt="Departamento de Salud Municipal de Padre Las Casas"
            className="h-11 w-auto max-w-[190px] object-contain sm:max-w-[220px]"
          />
        </Link>

        <nav
          aria-label="Navegación principal"
          className="hidden items-center gap-0.5 xl:flex"
        >
          <NavLink to="/" end className={navLinkClass}>
            Portal ciudadano
          </NavLink>
          <NavLink to="/solicitud" className={navLinkClass}>
            Ingresar requerimiento
          </NavLink>
          <NavLink to="/consulta" className={navLinkClass}>
            Consultar estado
          </NavLink>
          <NavLink to="/encuesta" className={navLinkClass}>
            Encuesta de satisfacción
          </NavLink>
          <NavLink to="/quienes-somos" className={navLinkClass}>
            Quiénes somos
          </NavLink>

          <div className="relative" ref={dropdownRef}>
            <button
              type="button"
              aria-expanded={dropdownAbierto}
              aria-controls="menu-establecimientos"
              onClick={() => setDropdownAbierto((abierto) => !abierto)}
              className={`${navLinkClass({ isActive: enEstablecimientos })} inline-flex items-center gap-1`}
            >
              Establecimientos
              <svg
                aria-hidden="true"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="2"
                className={`size-3.5 transition-transform ${
                  dropdownAbierto ? 'rotate-180' : ''
                }`}
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  d="m6 9 6 6 6-6"
                />
              </svg>
            </button>

            {dropdownAbierto && (
              <div
                id="menu-establecimientos"
                onClick={() => setDropdownAbierto(false)}
                className="absolute top-full left-0 z-50 mt-2 w-72 rounded-xl border border-slate-200 bg-white p-2 shadow-lg shadow-slate-900/10 ring-1 ring-slate-900/5"
              >
                <p className="px-3 pt-1 pb-2 text-[11px] font-semibold tracking-wide text-slate-500 uppercase">
                  Nuestra red de establecimientos
                </p>
                <ul className="space-y-0.5">
                  {ESTABLECIMIENTOS_PUBLICOS.map((establecimiento) => (
                    <li key={establecimiento.slug}>
                      <Link
                        to={`/establecimientos/${establecimiento.slug}`}
                        className="flex items-start gap-2.5 rounded-lg px-3 py-2 text-sm text-slate-700 transition-colors hover:bg-brand-50 hover:text-brand-700 focus-visible:bg-brand-50"
                      >
                        <span
                          aria-hidden="true"
                          className="mt-1.5 size-1.5 shrink-0 rounded-full bg-brand-400"
                        />
                        {establecimiento.nombre}
                      </Link>
                    </li>
                  ))}
                </ul>
                <div className="mt-1 border-t border-slate-100 pt-1">
                  <Link
                    to="/establecimientos"
                    className="flex items-center justify-between rounded-lg px-3 py-2 text-xs font-semibold text-brand-700 transition-colors hover:bg-brand-50"
                  >
                    Ver todos los establecimientos
                    <svg
                      aria-hidden="true"
                      viewBox="0 0 24 24"
                      fill="none"
                      stroke="currentColor"
                      strokeWidth="2"
                      className="size-3.5"
                    >
                      <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        d="M5 12h14m-5-5 5 5-5 5"
                      />
                    </svg>
                  </Link>
                </div>
              </div>
            )}
          </div>

          <NavLink to="/login" className={navLinkClass}>
            Acceso funcionarios
          </NavLink>
        </nav>

        <button
          type="button"
          aria-expanded={menuAbierto}
          aria-controls="menu-movil"
          aria-label={menuAbierto ? 'Cerrar menú' : 'Abrir menú'}
          onClick={() => setMenuAbierto((abierto) => !abierto)}
          className="grid size-10 place-items-center rounded-lg border border-slate-200 text-slate-700 transition-colors hover:bg-slate-100 xl:hidden"
        >
          {menuAbierto ? (
            <svg
              aria-hidden="true"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="2"
              className="size-5"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                d="M6 6l12 12M18 6 6 18"
              />
            </svg>
          ) : (
            <svg
              aria-hidden="true"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="2"
              className="size-5"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                d="M4 7h16M4 12h16M4 17h16"
              />
            </svg>
          )}
        </button>
      </div>

      {menuAbierto && (
        <nav
          id="menu-movil"
          aria-label="Navegación principal móvil"
          onClick={(event) => {
            if ((event.target as HTMLElement).closest('a')) {
              setMenuAbierto(false)
            }
          }}
          className="max-h-[calc(100dvh-4rem)] overflow-y-auto border-t border-slate-200 bg-white xl:hidden"
        >
          <div className="mx-auto flex w-full max-w-7xl flex-col gap-0.5 px-4 py-3">
            <NavLink to="/" end className={mobileLinkClass}>
              Portal ciudadano
            </NavLink>
            <NavLink to="/solicitud" className={mobileLinkClass}>
              Ingresar requerimiento
            </NavLink>
            <NavLink to="/consulta" className={mobileLinkClass}>
              Consultar estado
            </NavLink>
            <NavLink to="/encuesta" className={mobileLinkClass}>
              Encuesta de satisfacción
            </NavLink>
            <NavLink to="/quienes-somos" className={mobileLinkClass}>
              Quiénes somos
            </NavLink>

            <p className="px-3 pt-3 text-[11px] font-semibold tracking-wide text-slate-500 uppercase">
              Establecimientos
            </p>
            <div className="mt-1 ml-3 flex flex-col gap-0.5 border-l border-brand-100 pl-3">
              {ESTABLECIMIENTOS_PUBLICOS.map((establecimiento) => (
                <NavLink
                  key={establecimiento.slug}
                  to={`/establecimientos/${establecimiento.slug}`}
                  className={mobileLinkClass}
                >
                  {establecimiento.nombre}
                </NavLink>
              ))}
              <Link
                to="/establecimientos"
                className="rounded-lg px-3 py-2.5 text-sm font-semibold text-brand-700 transition-colors hover:bg-brand-50"
              >
                Ver todos los establecimientos
              </Link>
            </div>

            <NavLink
              to="/login"
              className="mt-2 rounded-xl bg-brand-600 px-4 py-2.5 text-center text-sm font-semibold text-white shadow-sm transition-colors hover:bg-brand-700"
            >
              Acceso funcionarios
            </NavLink>
          </div>
        </nav>
      )}
    </header>
  )
}
