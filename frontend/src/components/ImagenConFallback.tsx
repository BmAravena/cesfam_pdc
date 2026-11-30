import { useState } from 'react'

interface ImagenConFallbackProps {
  /** Ruta pública de la imagen, por ejemplo `/images/sede_pulmahue.png`. */
  src?: string
  alt: string
  /** Nombre que se muestra si la imagen no existe o falla al cargar. */
  nombre: string
  /** `cover` para fotografías de sedes, `contain` para logos institucionales. */
  fit?: 'cover' | 'contain'
  loading?: 'lazy' | 'eager'
  className?: string
}

/**
 * Imagen con manejo seguro de errores. Si `src` no está definido o la carga
 * falla, muestra un bloque acorde a la identidad visual verde del portal.
 */
export function ImagenConFallback({
  src,
  alt,
  nombre,
  fit = 'cover',
  loading = 'lazy',
  className = '',
}: ImagenConFallbackProps) {
  const [errorCarga, setErrorCarga] = useState(false)

  if (!src || errorCarga) {
    return (
      <div
        role="img"
        aria-label={`${nombre} — imagen no disponible`}
        className={`flex h-full w-full flex-col items-center justify-center gap-2 bg-[radial-gradient(circle_at_top,#d7f3e8,#effaf6_75%)] p-4 text-center ${className}`}
      >
        <span
          aria-hidden="true"
          className="grid size-12 place-items-center rounded-2xl border border-brand-200 bg-white/80 text-brand-700 shadow-sm"
        >
          <svg
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="1.8"
            className="size-6"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              d="M4 21V7.5L12 3l8 4.5V21M9 21v-5h6v5M9 10h.01M15 10h.01M9 13.5h.01M15 13.5h.01"
            />
          </svg>
        </span>
        <span className="text-xs font-semibold text-brand-800">{nombre}</span>
        <span className="text-[11px] font-medium text-brand-700/80">
          Imagen no disponible
        </span>
      </div>
    )
  }

  return (
    <img
      src={src}
      alt={alt}
      loading={loading}
      onError={() => setErrorCarga(true)}
      className={`h-full w-full ${
        fit === 'contain' ? 'object-contain' : 'object-cover'
      } ${className}`}
    />
  )
}
