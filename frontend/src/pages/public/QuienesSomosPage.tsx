import { Link } from 'react-router-dom'

import { EstablecimientoCard } from '../../components/EstablecimientoCard'
import { ImagenConFallback } from '../../components/ImagenConFallback'
import { ESTABLECIMIENTOS_RED } from '../../data/establecimientos'

const pilares = [
  {
    titulo: 'Misión',
    detalle:
      'Recibir, gestionar y dar respuesta oportuna a las solicitudes, reclamos, sugerencias y felicitaciones de las personas usuarias de la red de salud municipal de Padre Las Casas.',
  },
  {
    titulo: 'Visión',
    detalle:
      'Ser un canal de comunicación confiable y cercano, que fortalezca la confianza entre la comunidad y los establecimientos de atención primaria de la comuna.',
  },
  {
    titulo: 'Compromiso',
    detalle:
      'Asegurar un trato respetuoso, transparencia en cada etapa y trazabilidad de los casos, resguardando los datos personales de quienes confían en la OIRS.',
  },
]

export function QuienesSomosPage() {
  return (
    <>
      <section className="relative overflow-hidden bg-brand-950">
        <div
          aria-hidden="true"
          className="pointer-events-none absolute inset-0 bg-[radial-gradient(circle_at_top_right,rgba(34,157,128,0.35),transparent_55%)]"
        />
        <div className="relative mx-auto grid w-full max-w-6xl gap-10 px-4 py-16 sm:py-20 lg:grid-cols-[1.15fr_0.85fr] lg:items-center">
          <div>
            <span className="inline-flex items-center gap-2 rounded-full border border-white/20 bg-white/10 px-3 py-1 text-xs font-medium text-brand-100">
              Departamento de Salud Municipal
            </span>
            <h1 className="mt-5 max-w-3xl text-4xl font-semibold tracking-tight text-white sm:text-5xl">
              Quiénes somos
            </h1>
            <p className="mt-4 max-w-2xl text-base leading-relaxed text-brand-100 sm:text-lg">
              La Oficina de Informaciones, Reclamos y Sugerencias (OIRS) es el
              canal oficial para que la comunidad se comunique con los
              establecimientos de salud de Padre Las Casas.
            </p>
          </div>

          <div className="rounded-2xl border border-white/15 bg-white p-5 shadow-2xl shadow-brand-950/30 sm:p-6">
            <div className="aspect-[16/9] w-full overflow-hidden rounded-xl bg-white">
              <ImagenConFallback
                src="/images/logo cesfam.jpg"
                alt="Logo del Departamento de Salud Municipal de Padre Las Casas"
                nombre="Departamento de Salud Municipal"
                fit="contain"
                loading="eager"
              />
            </div>
            <p className="mt-3 text-center text-xs font-medium text-slate-500">
              Red de salud municipal de Padre Las Casas
            </p>
          </div>
        </div>
      </section>

      <section className="mx-auto w-full max-w-6xl px-4 py-14 sm:py-20">
        <div className="grid gap-10 lg:grid-cols-[1.15fr_0.85fr] lg:items-start">
          <div>
            <p className="text-xs font-semibold tracking-wide text-brand-700 uppercase">
              Nuestra oficina
            </p>
            <h2 className="mt-2 text-2xl font-semibold tracking-tight text-slate-900 sm:text-3xl">
              Un canal cercano para tu voz
            </h2>
            <div className="mt-4 space-y-4 text-sm leading-relaxed text-slate-600 sm:text-base">
              <p>
                La OIRS del CESFAM Padre Las Casas recibe y coordina las
                consultas, reclamos, sugerencias y felicitaciones de las
                personas que se atienden en la red comunal de salud municipal.
              </p>
              <p>
                Cada requerimiento ingresado recibe un código de seguimiento
                que permite conocer su estado en línea, de forma simple y
                transparente. El equipo OIRS gestiona los casos junto a los
                establecimientos y resguarda la confidencialidad de los datos
                personales.
              </p>
              <p>
                Este portal complementa la atención presencial y telefónica,
                facilitando el acceso a los canales oficiales desde cualquier
                lugar y en cualquier momento.
              </p>
            </div>

            <div className="mt-8 flex flex-wrap gap-3">
              <Link
                to="/solicitud"
                className="rounded-xl bg-brand-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition-colors hover:bg-brand-700"
              >
                Ingresar requerimiento
              </Link>
              <Link
                to="/consulta"
                className="rounded-xl border border-slate-300 bg-white px-5 py-2.5 text-sm font-semibold text-slate-700 transition-colors hover:bg-slate-50"
              >
                Consultar estado
              </Link>
            </div>
          </div>

          <aside className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
            <h2 className="text-sm font-semibold tracking-wide text-slate-900 uppercase">
              Horario de atención
            </h2>
            <dl className="mt-4 space-y-3 text-sm text-slate-700">
              <div className="flex items-center justify-between gap-4 border-b border-slate-100 pb-3">
                <dt className="text-slate-500">Lunes a jueves</dt>
                <dd className="font-medium">08:00 – 16:30</dd>
              </div>
              <div className="flex items-center justify-between gap-4 border-b border-slate-100 pb-3">
                <dt className="text-slate-500">Viernes</dt>
                <dd className="font-medium">08:00 – 15:30</dd>
              </div>
              <div className="flex items-center justify-between gap-4">
                <dt className="text-slate-500">Teléfono</dt>
                <dd className="font-medium">(45) 2 000 000</dd>
              </div>
            </dl>
            <p className="mt-5 rounded-xl border border-brand-100 bg-brand-50 p-3 text-xs leading-relaxed text-brand-800">
              Para urgencias médicas acude al servicio de urgencia más cercano
              o llama al 131.
            </p>
          </aside>
        </div>
      </section>

      <section className="border-y border-slate-200 bg-white">
        <div className="mx-auto w-full max-w-6xl px-4 py-14 sm:py-20">
          <div className="max-w-2xl">
            <p className="text-xs font-semibold tracking-wide text-brand-700 uppercase">
              Nuestro compromiso
            </p>
            <h2 className="mt-2 text-2xl font-semibold tracking-tight text-slate-900 sm:text-3xl">
              Una gestión cercana y transparente
            </h2>
          </div>

          <div className="mt-8 grid gap-5 md:grid-cols-3">
            {pilares.map((pilar) => (
              <article
                key={pilar.titulo}
                className="rounded-2xl border border-slate-200 bg-slate-50 p-6"
              >
                <span
                  aria-hidden="true"
                  className="grid size-10 place-items-center rounded-xl bg-brand-100 text-brand-700"
                >
                  <svg
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    strokeWidth="2"
                    className="size-5"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      d="m5 13 4 4L19 7"
                    />
                  </svg>
                </span>
                <h3 className="mt-4 text-base font-semibold text-slate-900">
                  {pilar.titulo}
                </h3>
                <p className="mt-2 text-sm leading-relaxed text-slate-600">
                  {pilar.detalle}
                </p>
              </article>
            ))}
          </div>
        </div>
      </section>

      <section className="mx-auto w-full max-w-6xl px-4 py-14 sm:py-20">
        <div className="flex flex-wrap items-end justify-between gap-4">
          <div className="max-w-2xl">
            <p className="text-xs font-semibold tracking-wide text-brand-700 uppercase">
              Red comunal
            </p>
            <h2 className="mt-2 text-2xl font-semibold tracking-tight text-slate-900 sm:text-3xl">
              Nuestros establecimientos
            </h2>
            <p className="mt-2 text-sm leading-relaxed text-slate-600">
              Conoce los centros y servicios que forman parte de la red OIRS
              de Padre Las Casas.
            </p>
          </div>
          <Link
            to="/establecimientos"
            className="text-sm font-semibold text-brand-700 hover:underline"
          >
            Ver todos
          </Link>
        </div>

        <div className="mt-8 grid gap-5 sm:grid-cols-2">
          {ESTABLECIMIENTOS_RED.map((establecimiento) => (
            <EstablecimientoCard
              key={establecimiento.slug}
              establecimiento={establecimiento}
            />
          ))}
        </div>
      </section>

      <section className="mx-auto w-full max-w-6xl px-4 pb-16 sm:pb-20">
        <div className="rounded-2xl border border-brand-200 bg-brand-50 p-6 sm:flex sm:items-center sm:justify-between sm:gap-6 sm:p-8">
          <div>
            <h2 className="text-lg font-semibold text-brand-900">
              ¿Tienes una consulta o sugerencia?
            </h2>
            <p className="mt-1 text-sm leading-relaxed text-brand-800">
              Ingresa tu requerimiento en línea y recibe un código para seguir
              su estado.
            </p>
          </div>
          <Link
            to="/solicitud"
            className="mt-4 inline-flex shrink-0 rounded-xl bg-brand-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition-colors hover:bg-brand-700 sm:mt-0"
          >
            Ingresar requerimiento
          </Link>
        </div>
      </section>
    </>
  )
}
