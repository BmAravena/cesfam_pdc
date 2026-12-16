import { useMemo } from 'react'

import { ANIO_ACTUAL, ANIOS_DISPONIBLES } from '../../lib/anios'
import { queryKeys } from '../../lib/queryKeys'
import { useCachedQuery } from '../../lib/useCachedQuery'
import { obtenerAniosRequerimientos } from '../../services/requerimientos'

function combinar(anios: number[]): number[] {
  return Array.from(
    new Set([ANIO_ACTUAL, ...anios, ...ANIOS_DISPONIBLES]),
  ).sort((a, b) => b - a)
}

/**
 * Años seleccionables para los filtros. Combina los años con datos reales
 * (según el alcance del rol) con el rango de respaldo. Se cachea por sesión.
 */
export function useAniosRequerimientos(): number[] {
  const { data } = useCachedQuery<number[]>(
    queryKeys.aniosRequerimientos,
    obtenerAniosRequerimientos,
  )

  return useMemo(() => combinar(data ?? []), [data])
}
