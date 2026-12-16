import {
  useCallback,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from 'react'
import { useNavigate } from 'react-router-dom'

import {
  clearToken,
  getCurrentUser,
  isAuthenticated as hasValidSession,
  setToken,
  type JwtPayload,
} from '../../lib/auth'
import { fetchWithCache, invalidateCache } from '../../lib/dataCache'
import { queryKeys } from '../../lib/queryKeys'
import { UNAUTHORIZED_EVENT } from '../../services/api'
import {
  listarEstablecimientos,
  type Establecimiento,
} from '../../services/establecimientos'
import { obtenerPerfil, type Usuario } from '../../services/usuarios'
import { AuthContext, type AuthContextValue } from './context'
import {
  resolverNombreEstablecimiento,
  resolverNombreUsuario,
} from './sessionLabels'

export function AuthProvider({ children }: { children: ReactNode }) {
  const navigate = useNavigate()
  const [user, setUser] = useState<JwtPayload | null>(() =>
    hasValidSession() ? getCurrentUser() : null,
  )
  const [perfil, setPerfil] = useState<Usuario | null>(null)
  const [establecimientos, setEstablecimientos] = useState<Establecimiento[]>([])

  const login = useCallback((token: string) => {
    invalidateCache()
    setPerfil(null)
    setEstablecimientos([])
    setToken(token)
    setUser(getCurrentUser())
  }, [])

  // El JWT solo trae IDs; el nombre del usuario y de la sede se resuelven con
  // el perfil autenticado y el catálogo público. Si alguna consulta falla, los
  // helpers de presentación usan un respaldo seguro.
  useEffect(() => {
    if (!user) return

    let activo = true

    Promise.allSettled([
      fetchWithCache(queryKeys.perfil, obtenerPerfil),
      fetchWithCache(queryKeys.establecimientos, listarEstablecimientos),
    ]).then(
      ([resultadoPerfil, resultadoEstablecimientos]) => {
        if (!activo) return
        if (resultadoPerfil.status === 'fulfilled') {
          setPerfil(resultadoPerfil.value)
        }
        if (resultadoEstablecimientos.status === 'fulfilled') {
          setEstablecimientos(resultadoEstablecimientos.value)
        }
      },
    )

    return () => {
      activo = false
    }
  }, [user])

  const logout = useCallback(() => {
    clearToken()
    invalidateCache()
    setUser(null)
    setPerfil(null)
    setEstablecimientos([])
    navigate('/login', { replace: true })
  }, [navigate])

  // El interceptor de Axios emite este evento ante un 401.
  useEffect(() => {
    function handleUnauthorized() {
      invalidateCache()
      setUser(null)
      setPerfil(null)
      setEstablecimientos([])
      navigate('/login', {
        replace: true,
        state: { reason: 'session-expired' },
      })
    }

    window.addEventListener(UNAUTHORIZED_EVENT, handleUnauthorized)
    return () => window.removeEventListener(UNAUTHORIZED_EVENT, handleUnauthorized)
  }, [navigate])

  const value = useMemo<AuthContextValue>(
    () => ({
      user,
      isAuthenticated: user !== null,
      nombreUsuario: resolverNombreUsuario(user, perfil),
      nombreEstablecimiento: resolverNombreEstablecimiento(
        user,
        perfil,
        establecimientos,
      ),
      login,
      logout,
    }),
    [user, perfil, establecimientos, login, logout],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}
