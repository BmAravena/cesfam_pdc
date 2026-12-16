import { useEffect, useRef, useState } from 'react'

import { getErrorMessage } from '../services/api'
import { fetchWithCache, getCachedEntry } from './dataCache'

export interface CachedQueryOptions {
  /** Tiempo en ms durante el cual no se vuelve a pedir si la caché es reciente. */
  maxAgeMs?: number
  /** Cambiar este valor fuerza una recarga (p. ej. tras una mutación). */
  reloadToken?: number
}

export interface CachedQueryResult<T> {
  data: T | undefined
  loading: boolean
  error: string | null
}

const MAX_AGE_DEFAULT_MS = 10_000

/**
 * Hook de consulta con caché stale-while-revalidate.
 *
 * - Si hay datos en caché, se muestran de inmediato y `loading` queda en false.
 * - Si no hay datos, se comporta igual que una carga normal.
 * - Al cambiar `key` o `reloadToken`, se refresca.
 */
export function useCachedQuery<T>(
  key: string,
  fetcher: () => Promise<T>,
  options: CachedQueryOptions = {},
): CachedQueryResult<T> {
  const { maxAgeMs = MAX_AGE_DEFAULT_MS, reloadToken = 0 } = options
  const fetcherRef = useRef(fetcher)
  fetcherRef.current = fetcher

  const initialEntry = getCachedEntry<T>(key)
  const [data, setData] = useState<T | undefined>(initialEntry?.data)
  const [loading, setLoading] = useState<boolean>(initialEntry === undefined)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let activo = true
    const entry = getCachedEntry<T>(key)
    const esRecarga = reloadToken > 0

    if (entry) {
      setData(entry.data)
      setLoading(false)
      setError(null)

      const fresca = Date.now() - entry.updatedAt < maxAgeMs
      if (!esRecarga && fresca) {
        return () => {
          activo = false
        }
      }
    } else {
      setLoading(true)
      setError(null)
    }

    fetchWithCache(key, () => fetcherRef.current(), esRecarga)
      .then((resultado) => {
        if (!activo) return
        setData(resultado)
        setLoading(false)
        setError(null)
      })
      .catch((requestError) => {
        if (!activo) return
        const cached = getCachedEntry<T>(key)
        if (cached) {
          setData(cached.data)
        }
        setLoading(false)
        setError(getErrorMessage(requestError))
      })

    return () => {
      activo = false
    }
  }, [key, reloadToken, maxAgeMs])

  return { data, loading, error }
}
