import type { JwtPayload } from '../../lib/auth'
import type { Establecimiento } from '../../services/establecimientos'
import type { Usuario } from '../../services/usuarios'

function textoNoVacio(value: unknown): string | null {
  if (typeof value !== 'string') return null
  const limpio = value.trim()
  return limpio.length > 0 ? limpio : null
}

/** Nombre visible del usuario, con respaldo en el ID si el perfil no cargó. */
export function resolverNombreUsuario(
  user: JwtPayload | null,
  perfil: Usuario | null,
): string {
  const nombre =
    textoNoVacio(perfil?.nombre) ?? textoNoVacio(user?.nombre)

  if (nombre) return nombre

  const idUsuario = perfil?.id_usuario ?? user?.id_usuario
  return idUsuario ? `Usuario #${idUsuario}` : '—'
}

/**
 * Nombre del establecimiento de la sesión.
 *
 * Se usa el perfil (fuente autoritativa) y, si no está disponible, el claim
 * del JWT. El catálogo traduce el ID a `nombre_centro`; para roles globales
 * (sin sede) se mantiene "Todas las sedes".
 */
export function resolverNombreEstablecimiento(
  user: JwtPayload | null,
  perfil: Usuario | null,
  establecimientos: Establecimiento[],
): string {
  const idEstablecimiento = perfil
    ? perfil.id_establecimiento
    : user?.id_establecimiento

  if (idEstablecimiento === null || idEstablecimiento === undefined) {
    return 'Todas las sedes'
  }

  const establecimiento = establecimientos.find(
    (item) => item.id_establecimiento === idEstablecimiento,
  )
  const nombre = textoNoVacio(establecimiento?.nombre_centro)

  return nombre ?? `Sede #${idEstablecimiento}`
}
