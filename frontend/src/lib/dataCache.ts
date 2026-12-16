/**
 * Caché en memoria para respuestas GET del panel.
 *
 * Permite mostrar datos ya visitados de inmediato y refrescar en segundo
 * plano, sin cambiar la estructura visual de las páginas.
 */

export interface CacheEntry<T> {
  data: T
  updatedAt: number
}

const cache = new Map<string, CacheEntry<unknown>>()
const inflight = new Map<string, Promise<unknown>>()
let generation = 0

export function getCachedEntry<T>(key: string): CacheEntry<T> | undefined {
  return cache.get(key) as CacheEntry<T> | undefined
}

export function setCached<T>(key: string, data: T): void {
  cache.set(key, { data, updatedAt: Date.now() })
}

/** Limpia toda la caché (por ejemplo al iniciar o cerrar sesión). */
export function invalidateCache(prefix?: string): void {
  if (!prefix) {
    generation += 1
    cache.clear()
    inflight.clear()
    return
  }

  for (const key of Array.from(cache.keys())) {
    if (key.startsWith(prefix)) cache.delete(key)
  }
  for (const key of Array.from(inflight.keys())) {
    if (key.startsWith(prefix)) inflight.delete(key)
  }
}

export function fetchWithCache<T>(
  key: string,
  fetcher: () => Promise<T>,
  force = false,
): Promise<T> {
  if (!force) {
    const pending = inflight.get(key) as Promise<T> | undefined
    if (pending) return pending
  }

  const currentGeneration = generation
  const promise = fetcher()
    .then((data) => {
      if (currentGeneration === generation) {
        setCached(key, data)
      }
      return data
    })
    .finally(() => {
      if (inflight.get(key) === promise) {
        inflight.delete(key)
      }
    })

  inflight.set(key, promise)
  return promise
}

/** Precarga una consulta si todavía no está en caché (para hover en menú). */
export function prefetchCached<T>(
  key: string,
  fetcher: () => Promise<T>,
): void {
  if (cache.has(key)) return
  void fetchWithCache(key, fetcher).catch(() => {
    // Si falla la precarga, la página lo reintentará al montarse.
  })
}
