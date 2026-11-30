import { Link, useParams } from 'react-router-dom'

import { ImagenConFallback } from '../../components/ImagenConFallback'
import { buscarEstablecimientoPorSlug } from '../../data/establecimientos'

export function EstablecimientoDetallePage() {
  const { slug } = useParams()
  const establecimiento = buscarEstablecimientoPorSlug(slug)

  if (!establecimiento) {
    return (
      <section className="mx-auto flex w-full max-w-xl flex-col items-center px-4 py-20 text-center">
        <p className="text-sm font-semibold tracking-wide text-brand-700 uppercase">
          Establecimiento no encontrado
        </p>
        <h1 className="mt-3 text-3xl font-semibold tracking-tight text-slate-900">
          No pudimos encontrar este centro
        </h1>
        <p className="mt-2 text-sm text-slate-600">
          La dirección que intentaste abrir no corresponde a un establecimiento
          de la red OIRS.
        </p>
        <Link
          to="/establecimientos"
          className="mt-6 rounded-xl bg-brand-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition-colors hover:bg-brand-700"
        >
          Ver todos los establecimientos
        </Link>
      </section>
    )
  }

  const mapaUrl = `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(
    `${establecimiento.nombre}, ${establecimiento.direccion}`,
  )}`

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
            <Link
              to="/establecimientos"
              className="transition-colors hover:text-white"
            >
              Establecimientos
            </Link>
            <span aria-hidden="true" className="mx-2">
              /
            </span>
            <span className="text-brand-100">{establecimiento.nombre}</span>
          </nav>

          <div className="mt-5 grid gap-8 lg:grid-cols-[1.15fr_0.85fr] lg:items-center">
            <div>
              <span className="inline-flex items-center rounded-full border border-white/20 bg-white/10 px-3 py-1 text-xs font-medium text-brand-100">
                {establecimiento.tipo}
              </span>
              <h1 className="mt-3 max-w-3xl text-3xl font-semibold tracking-tight text-white sm:text-5xl">
                {establecimiento.nombre}
              </h1>
              <p className="mt-4 flex max-w-2xl items-start gap-2 text-sm leading-relaxed text-brand-100 sm:text-base">
                <svg
                  aria-hidden="true"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="1.8"
                  className="mt-0.5 size-4 shrink-0 text-brand-300 sm:size-5"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    d="M12 21s7-5.4 7-11a7 7 0 1 0-14 0c0 5.6 7 11 7 11Z"
                  />
                  <circle cx="12" cy="10" r="2.5" />
                </svg>
                {establecimiento.direccion}
              </p>
            </div>

            <div className="overflow-hidden rounded-2xl border border-white/15 bg-white/10 p-2 shadow-2xl shadow-brand-950/30">
              <div className="aspect-[4/3] w-full overflow-hidden rounded-xl bg-brand-900">
                <ImagenConFallback
                  key={establecimiento.slug}
                  src={establecimiento.imagen}
                  alt={`Fachada del ${establecimiento.nombre}`}
                  nombre={establecimiento.nombre}
                  loading="eager"
                />
              </div>
            </div>
          </div>
        </div>
      </section>

      <section className="mx-auto w-full max-w-6xl px-4 py-14 sm:py-20">
        <div className="grid gap-8 lg:grid-cols-[1.15fr_0.85fr] lg:items-start">
          <div>
            <h2 className="text-2xl font-semibold tracking-tight text-slate-900">
              Sobre este establecimiento
            </h2>
            <p className="mt-3 text-sm leading-relaxed text-slate-600 sm:text-base">
              {establecimiento.descripcion}
            </p>

            <div className="mt-8 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
              <h3 className="text-sm font-semibold tracking-wide text-slate-900 uppercase">
                ¿Cómo presentar un requerimiento?
              </h3>
              <p className="mt-2 text-sm leading-relaxed text-slate-600">
                Ingresa tu solicitud, reclamo, sugerencia o felicitación
                seleccionando este establecimiento. Al finalizar recibirás un
                código para consultar el estado del caso en línea.
              </p>
              <div className="mt-4 flex flex-wrap gap-3">
                <Link
                  to="/solicitud"
                  className="rounded-xl bg-brand-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition-colors hover:bg-brand-700"
                >
                  Ingresar requerimiento
                </Link>
                <Link
                  to="/consulta"
                  className="rounded-xl border border-slate-300 bg-white px-5 py-2.5 text-sm font-semibold text-slate-700 transition-colors hover:bg-slate-50"
                >
                  Consultar estado
                </Link>
              </div>
            </div>
          </div>

          <aside className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
            <h2 className="text-sm font-semibold tracking-wide text-slate-900 uppercase">
              Datos del establecimiento
            </h2>
            <dl className="mt-4 space-y-4 text-sm">
              <div>
                <dt className="text-slate-500">Tipo de centro</dt>
                <dd className="mt-0.5 font-medium text-slate-900">
                  {establecimiento.tipo}
                </dd>
              </div>
              <div>
                <dt className="text-slate-500">Comuna</dt>
                <dd className="mt-0.5 font-medium text-slate-900">
                  {establecimiento.comuna}
                </dd>
              </div>
              <div>
                <dt className="text-slate-500">Dirección</dt>
                <dd className="mt-0.5 font-medium text-slate-900">
                  {establecimiento.direccion}
                </dd>
              </div>
            </dl>

            <a
              href={mapaUrl}
              target="_blank"
              rel="noreferrer"
              className="mt-5 inline-flex items-center gap-1.5 rounded-xl border border-brand-200 px-4 py-2 text-sm font-semibold text-brand-700 transition-colors hover:bg-brand-50"
            >
              Ver ubicación en el mapa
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
            </a>

            <p className="mt-5 border-t border-slate-100 pt-4 text-xs leading-relaxed text-slate-500">
              Para urgencias médicas acude al servicio de urgencia más cercano
              o llama al 131.
            </p>
          </aside>
        </div>

        <div className="mt-10">
          <Link
            to="/establecimientos"
            className="text-sm font-semibold text-brand-700 hover:underline"
          >
            ← Volver a todos los establecimientos
          </Link>
        </div>
      </section>
    </>
  )
}
