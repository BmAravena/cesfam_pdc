import { createBrowserRouter } from 'react-router-dom'

import { RequireAuth } from '../components/RequireAuth'
import { ForgotPasswordPage } from '../features/auth/ForgotPasswordPage'
import { LoginPage } from '../features/auth/LoginPage'
import { ResetPasswordPage } from '../features/auth/ResetPasswordPage'
import { PrivateLayout } from '../layouts/PrivateLayout'
import { PublicLayout } from '../layouts/PublicLayout'
import { RootLayout } from '../layouts/RootLayout'
import { NotFoundPage } from '../pages/NotFoundPage'
import { AuditoriaPage } from '../pages/private/AuditoriaPage'
import { DashboardPage } from '../pages/private/DashboardPage'
import { EstablecimientosPage } from '../pages/private/EstablecimientosPage'
import { MetricasPage } from '../pages/private/MetricasPage'
import { RequerimientosPage } from '../pages/private/RequerimientosPage'
import { UsuariosPage } from '../pages/private/UsuariosPage'
import { ConsultaPage } from '../pages/public/ConsultaPage'
import { EncuestaPage } from '../pages/public/EncuestaPage'
import { EstablecimientoDetallePage } from '../pages/public/EstablecimientoDetallePage'
import { EstablecimientosPage as EstablecimientosPublicPage } from '../pages/public/EstablecimientosPage'
import { NuevaSolicitudPage } from '../pages/public/NuevaSolicitudPage'
import { PortalPage } from '../pages/public/PortalPage'
import { QuienesSomosPage } from '../pages/public/QuienesSomosPage'
import { ADMIN_ONLY, GESTION_ROLES, PANEL_ROLES } from '../lib/roles'

export const router = createBrowserRouter([
  {
    element: <RootLayout />,
    children: [
      // --- Vistas públicas: Portal Ciudadano ---
      {
        element: <PublicLayout />,
        children: [
          { index: true, element: <PortalPage /> },
          { path: 'solicitud', element: <NuevaSolicitudPage /> },
          { path: 'consulta', element: <ConsultaPage /> },
          { path: 'encuesta', element: <EncuestaPage /> },
          { path: 'quienes-somos', element: <QuienesSomosPage /> },
          { path: 'establecimientos', element: <EstablecimientosPublicPage /> },
          {
            path: 'establecimientos/:slug',
            element: <EstablecimientoDetallePage />,
          },
          { path: 'login', element: <LoginPage /> },
          { path: 'recuperar', element: <ForgotPasswordPage /> },
          { path: 'restablecer', element: <ResetPasswordPage /> },
        ],
      },

      // --- Vistas privadas: Panel interno de funcionarios ---
      {
        element: <RequireAuth allowedRoles={PANEL_ROLES} />,
        children: [
          {
            path: 'panel',
            element: <PrivateLayout />,
            children: [
              { index: true, element: <DashboardPage /> },
              { path: 'requerimientos', element: <RequerimientosPage /> },
              { path: 'metricas', element: <MetricasPage /> },
              {
                // Gestión de usuarios: exclusivo del Administrador.
                element: <RequireAuth allowedRoles={ADMIN_ONLY} />,
                children: [
                  { path: 'usuarios', element: <UsuariosPage /> },
                  {
                    path: 'establecimientos',
                    element: <EstablecimientosPage />,
                  },
                ],
              },
              {
                // Auditoría: Administrador y Encargado Comunal.
                element: <RequireAuth allowedRoles={GESTION_ROLES} />,
                children: [
                  { path: 'auditoria', element: <AuditoriaPage /> },
                ],
              },
            ],
          },
        ],
      },

      { path: '*', element: <NotFoundPage /> },
    ],
  },
])
