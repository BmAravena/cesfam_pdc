import { useState, type FormEvent } from 'react'
import { Link, useSearchParams } from 'react-router-dom'

import { getErrorMessage } from '../../services/api'
import { restablecerPassword } from '../../services/auth'

// Misma regla que el backend: 8+ caracteres, una mayúscula y un símbolo.
const PASSWORD_VALIDA = /^(?=.*[A-Z])(?=.*[^a-zA-Z0-9]).{8,}$/

export function ResetPasswordPage() {
  const [searchParams] = useSearchParams()
  const token = searchParams.get('token') ?? ''

  const [password, setPassword] = useState('')
  const [confirmacion, setConfirmacion] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [listo, setListo] = useState(false)
  const [isSubmitting, setIsSubmitting] = useState(false)

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (isSubmitting) return
    setError(null)

    if (!PASSWORD_VALIDA.test(password)) {
      setError(
        'La contraseña debe tener al menos 8 caracteres, una mayúscula y un carácter especial.',
      )
      return
    }
    if (password !== confirmacion) {
      setError('Las contraseñas no coinciden.')
      return
    }

    setIsSubmitting(true)
    try {
      await restablecerPassword(token, password)
      setListo(true)
    } catch (requestError) {
      setError(getErrorMessage(requestError))
    } finally {
      setIsSubmitting(false)
    }
  }

  if (!token) {
    return (
      <section className="mx-auto w-full max-w-md px-4 py-12 sm:py-20">
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm sm:p-8">
          <h1 className="text-2xl font-semibold tracking-tight text-slate-900">
            Enlace inválido
          </h1>
          <p className="mt-3 text-sm leading-relaxed text-slate-600">
            Falta el token de recuperación. Solicita un enlace nuevo.
          </p>
          <Link
            to="/recuperar"
            className="mt-6 inline-block rounded-xl bg-brand-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition-colors hover:bg-brand-700"
          >
            Solicitar enlace
          </Link>
        </div>
      </section>
    )
  }

  if (listo) {
    return (
      <section className="mx-auto w-full max-w-md px-4 py-12 sm:py-20">
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm sm:p-8">
          <h1 className="text-2xl font-semibold tracking-tight text-slate-900">
            Contraseña actualizada
          </h1>
          <p
            role="status"
            className="mt-4 rounded-xl border border-emerald-200 bg-emerald-50 p-3 text-sm text-emerald-900"
          >
            Tu contraseña se cambió correctamente. Ya puedes iniciar sesión.
          </p>
          <Link
            to="/login"
            className="mt-6 inline-block rounded-xl bg-brand-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition-colors hover:bg-brand-700"
          >
            Iniciar sesión
          </Link>
        </div>
      </section>
    )
  }

  return (
    <section className="mx-auto w-full max-w-md px-4 py-12 sm:py-20">
      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm sm:p-8">
        <h1 className="text-2xl font-semibold tracking-tight text-slate-900">
          Nueva contraseña
        </h1>
        <p className="mt-1 text-sm text-slate-600">
          Define la contraseña con la que ingresarás al panel.
        </p>

        <form onSubmit={handleSubmit} className="mt-6 space-y-4">
          <div>
            <label
              htmlFor="reset-password"
              className="mb-1.5 block text-sm font-medium text-slate-700"
            >
              Nueva contraseña
            </label>
            <input
              id="reset-password"
              type="password"
              required
              minLength={8}
              maxLength={128}
              autoComplete="new-password"
              autoFocus
              aria-describedby="reset-password-ayuda"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              className="w-full rounded-xl border border-slate-300 px-4 py-2.5 text-sm text-slate-900 shadow-sm focus:border-brand-500 focus:ring-2 focus:ring-brand-200 focus:outline-none"
            />
            <p
              id="reset-password-ayuda"
              className="mt-1 text-xs text-slate-500"
            >
              Mínimo 8 caracteres, al menos una mayúscula y un carácter
              especial.
            </p>
          </div>

          <div>
            <label
              htmlFor="reset-confirmacion"
              className="mb-1.5 block text-sm font-medium text-slate-700"
            >
              Repetir contraseña
            </label>
            <input
              id="reset-confirmacion"
              type="password"
              required
              minLength={8}
              maxLength={128}
              autoComplete="new-password"
              value={confirmacion}
              onChange={(event) => setConfirmacion(event.target.value)}
              className="w-full rounded-xl border border-slate-300 px-4 py-2.5 text-sm text-slate-900 shadow-sm focus:border-brand-500 focus:ring-2 focus:ring-brand-200 focus:outline-none"
            />
          </div>

          {error && (
            <p
              role="alert"
              className="rounded-xl border border-red-200 bg-red-50 p-3 text-sm text-red-800"
            >
              {error}
            </p>
          )}

          <button
            type="submit"
            aria-busy={isSubmitting}
            className="w-full rounded-xl bg-brand-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition-colors hover:bg-brand-700"
          >
            {isSubmitting ? 'Guardando…' : 'Guardar contraseña'}
          </button>
        </form>

        <p className="mt-6 text-center text-sm text-slate-500">
          <Link
            to="/login"
            className="font-medium text-brand-700 hover:underline"
          >
            Volver a iniciar sesión
          </Link>
        </p>
      </div>
    </section>
  )
}
