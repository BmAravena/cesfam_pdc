import { Outlet } from 'react-router-dom'

import { RouteAnnouncer } from '../components/RouteAnnouncer'
import { ServiceStatusBanner } from '../components/ServiceStatusBanner'
import { AuthProvider } from '../features/auth/AuthProvider'

/** Layout raíz: provee el estado de autenticación y los anuncios de ruta. */
export function RootLayout() {
  return (
    <AuthProvider>
      <RouteAnnouncer />
      <ServiceStatusBanner />
      <Outlet />
    </AuthProvider>
  )
}
