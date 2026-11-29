import { Link } from 'react-router-dom'

import { EstablecimientoCard } from '../../components/EstablecimientoCard'
import { ESTABLECIMIENTOS_PUBLICOS } from '../../data/establecimientos'

export function EstablecimientosPage() {
  return (
    <>
      <section className="relative overflow-hidden bg-brand-950">
        <div
          aria-hidden="true"
          className="pointer-events-none absolute inset-0 bg-[radial-gradient(circle_at_top_right,rgba(34,157,128,0.35),transparent_55%)]"
        />
        <div className="relative mx-auto w-full max-w-6xl px-4 py-14 sm:py-20">
          <nav aria-label="Miga de pan" className="text-xs text-brand-200">
            <Link to="/" className="transition-colors hover:text-white">
              Portal ciudadano
            </Link>
            <span aria-hidden="true" className="mx-2">
              /
            </span>
            <span className="text-brand-100">Establecimientos</span>
          </nav>
          <h1 className="mt-4 text-4xl font-semibold tracking-tight text-white sm:text-5xl">
            Nuestros establecimientos
          </h1>
          <p className="mt-4 max-w-2xl text-base leading-relaxed text-brand-100 sm:text-lg">
            Red de centros de salud familiar que forman parte de la OIRS del
            Departamento de Salud Municipal de Padre Las Casas.
          </p>
        </div>
      </section>

      <section className="mx-auto w-full max-w-6xl px-4 py-14 sm:py-20">
        <div className="grid gap-5 sm:grid-cols-2">
          {ESTABLECIMIENTOS_PUBLICOS.map((establecimiento) => (
            <EstablecimientoCard
              key={establecimiento.slug}
              establecimiento={establecimiento}
            />
          ))}
        </div>

        <div className="mt-12 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm sm:flex sm:items-center sm:justify-between sm:gap-6">
          <div>
            <h2 className="text-lg font-semibold text-slate-900">
              ¿Necesitas presentar un requerimiento?
            </h2>
            <p className="mt-1 text-sm leading-relaxed text-slate-600">
              Puedes ingresarlo en línea indicando el establecimiento
              correspondiente.
            </p>
          </div>
          <Link
            to="/solicitud"
            className="mt-4 inline-flex shrink-0 rounded-xl bg-brand-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition-colors hover:bg-brand-700 sm:mt-0"
          >
            Ingresar requerimiento
          </Link>
        </div>
      </section>
    </>
  )
}
