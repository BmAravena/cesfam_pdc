import { useState, type FormEvent } from 'react'
import { Link } from 'react-router-dom'

import { getErrorMessage } from '../../services/api'
import { solicitarRecuperacion } from '../../services/auth'

export function ForgotPasswordPage() {
  const [email, setEmail] = useState('')
  const [enviado, setEnviado] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [isSubmitting, setIsSubmitting] = useState(false)

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (isSubmitting) return
    setError(null)
    setIsSubmitting(true)

    try {
      await solicitarRecuperacion(email)
      setEnviado(true)
    } catch (requestError) {
      setError(getErrorMessage(requestError))
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <section className="mx-auto w-full max-w-md px-4 py-12 sm:py-20">
      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm sm:p-8">
        <h1 className="text-2xl font-semibold tracking-tight text-slate-900">
          Recuperar contraseña
        </h1>

        {enviado ? (
          <>
            <p
              role="status"
              className="mt-4 rounded-xl border border-emerald-200 bg-emerald-50 p-3 text-sm text-emerald-900"
            >
              Si el correo está registrado, recibirás un enlace para
              restablecer tu contraseña.
            </p>
            <p className="mt-3 text-sm leading-relaxed text-slate-600">
              Revisa también la carpeta de spam. El enlace vence en 30 minutos
              y solo puede usarse una vez.
            </p>
            <Link
              to="/login"
              className="mt-6 inline-block rounded-xl bg-brand-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition-colors hover:bg-brand-700"
            >
              Volver a iniciar sesión
            </Link>
          </>
        ) : (
          <>
            <p className="mt-1 text-sm text-slate-600">
              Ingresa el correo con el que te crearon la cuenta y te enviaremos
              un enlace para definir una nueva contraseña.
            </p>

            <form onSubmit={handleSubmit} className="mt-6 space-y-4">
              <div>
                <label
                  htmlFor="forgot-email"
                  className="mb-1.5 block text-sm font-medium text-slate-700"
                >
                  Correo electrónico
                </label>
                <input
                  id="forgot-email"
                  type="email"
                  required
                  autoComplete="email"
                  autoFocus
                  placeholder="nombre@cesfam.cl"
                  aria-invalid={error ? true : undefined}
                  aria-describedby={error ? 'forgot-error' : undefined}
                  value={email}
                  onChange={(event) => setEmail(event.target.value)}
                  className="w-full rounded-xl border border-slate-300 px-4 py-2.5 text-sm text-slate-900 shadow-sm placeholder:text-slate-500 focus:border-brand-500 focus:ring-2 focus:ring-brand-200 focus:outline-none"
                />
              </div>

              {error && (
                <p
                  id="forgot-error"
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
                {isSubmitting ? 'Enviando…' : 'Enviar enlace'}
              </button>
            </form>
          </>
        )}

        {!enviado && (
          <p className="mt-6 text-center text-sm text-slate-500">
            <Link
              to="/login"
              className="font-medium text-brand-700 hover:underline"
            >
              Volver a iniciar sesión
            </Link>
          </p>
        )}
      </div>
    </section>
  )
}
