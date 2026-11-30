import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { RouterProvider } from 'react-router-dom'

import { router } from './router'
import { instalarMensajesValidacionEnEspanol } from './lib/validacion'
import './index.css'

instalarMensajesValidacionEnEspanol()

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <RouterProvider router={router} />
  </StrictMode>,
)
