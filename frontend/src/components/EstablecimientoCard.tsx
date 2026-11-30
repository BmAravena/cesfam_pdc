import { Link } from 'react-router-dom'

import type { EstablecimientoPublico } from '../data/establecimientos'
import { ImagenConFallback } from './ImagenConFallback'

interface EstablecimientoCardProps {
  establecimiento: EstablecimientoPublico
}

/** Tarjeta reutilizable para presentar un establecimiento en las vistas públicas. */
export function EstablecimientoCard({
  establecimiento,
}: EstablecimientoCardProps) {
  return (
    <Link
      to={`/establecimientos/${establecimiento.slug}`}
      className="group flex flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm transition-all hover:-translate-y-0.5 hover:border-brand-200 hover:shadow-md focus-visible:-translate-y-0.5"
    >
      <div className="aspect-[16/10] w-full overflow-hidden bg-brand-50">
        <ImagenConFallback
          src={establecimiento.imagen}
          alt={`Fachada del ${establecimiento.nombre}`}
          nombre={establecimiento.nombre}
          className="transition-transform duration-300 group-hover:scale-[1.03]"
        />
      </div>

      <div className="flex flex-1 flex-col p-6">
        <span className="inline-flex w-fit items-center rounded-full border border-brand-200 bg-brand-50 px-2.5 py-1 text-xs font-semibold text-brand-700">
          {establecimiento.tipo}
        </span>

        <h3 className="mt-3 text-base font-semibold text-slate-900 transition-colors group-hover:text-brand-700">
          {establecimiento.nombre}
        </h3>

        <p className="mt-2 flex-1 text-sm leading-relaxed text-slate-600">
          {establecimiento.resumen}
        </p>

        <p className="mt-4 flex items-start gap-2 text-xs leading-relaxed text-slate-500">
          <svg
            aria-hidden="true"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="1.8"
            className="mt-0.5 size-4 shrink-0 text-brand-600"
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

        <span className="mt-5 inline-flex items-center gap-1.5 text-sm font-semibold text-brand-700">
          Ver detalle
          <svg
            aria-hidden="true"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="2"
            className="size-4 transition-transform group-hover:translate-x-0.5"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              d="M5 12h14m-5-5 5 5-5 5"
            />
          </svg>
        </span>
      </div>
    </Link>
  )
}
