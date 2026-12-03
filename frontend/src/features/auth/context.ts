import { createContext } from 'react'

import type { JwtPayload } from '../../lib/auth'

export interface AuthContextValue {
  user: JwtPayload | null
  isAuthenticated: boolean
  /** Nombre legible del usuario autenticado (nunca el ID si hay nombre). */
  nombreUsuario: string
  /** Nombre de la sede de la sesión, o "Todas las sedes" si es global. */
  nombreEstablecimiento: string
  login: (token: string) => void
  logout: () => void
}

export const AuthContext = createContext<AuthContextValue | null>(null)
