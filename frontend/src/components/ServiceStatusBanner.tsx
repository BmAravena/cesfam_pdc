import { useEffect, useState } from 'react'

import {
  SERVICE_AVAILABLE_EVENT,
  SERVICE_UNAVAILABLE_EVENT,
} from '../services/api'

const INTERVALO_COMPROBACION_MS = 30_000

/**
 * Aviso global cuando el backend o la base de datos dejan de responder.
 * Se activa con el interceptor de Axios (502/503/504) y se oculta cuando
 * una petición vuelve a funcionar o cuando /health responde 200.
 */
export function ServiceStatusBanner() {
  const [visible, setVisible] = useState(false)

  useEffect(() => {
    const mostrar = () => setVisible(true)
    const ocultar = () => setVisible(false)

    window.addEventListener(SERVICE_UNAVAILABLE_EVENT, mostrar)
    window.addEventListener(SERVICE_AVAILABLE_EVENT, ocultar)

    return () => {
      window.removeEventListener(SERVICE_UNAVAILABLE_EVENT, mostrar)
      window.removeEventListener(SERVICE_AVAILABLE_EVENT, ocultar)
    }
  }, [])

  useEffect(() => {
    if (!visible) return

    let cancelado = false

    const comprobar = async () => {
      try {
        const respuesta = await fetch('/health', { cache: 'no-store' })
        if (!cancelado && respuesta.ok) setVisible(false)
      } catch {
        // Sigue sin servicio; se reintenta en el próximo intervalo.
      }
    }

    const id = window.setInterval(comprobar, INTERVALO_COMPROBACION_MS)
    return () => {
      cancelado = true
      window.clearInterval(id)
    }
  }, [visible])

  if (!visible) return null

  return (
    <div
      role="alert"
      className="border-b border-amber-300 bg-amber-50 text-amber-950"
    >
      <div className="mx-auto flex w-full max-w-7xl flex-col gap-3 px-4 py-3 sm:flex-row sm:items-center sm:justify-between">
        <p className="text-sm">
          <strong className="font-semibold">
            Servicio temporalmente no disponible.
          </strong>{' '}
          Estamos trabajando para restablecerlo. Intente nuevamente en unos
          minutos.
        </p>
        <button
          type="button"
          onClick={() => window.location.reload()}
          className="shrink-0 rounded-lg border border-amber-400 bg-white px-3 py-1.5 text-sm font-semibold text-amber-900 transition-colors hover:bg-amber-100 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-amber-700"
        >
          Reintentar
        </button>
      </div>
    </div>
  )
}
