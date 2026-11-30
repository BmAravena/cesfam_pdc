/**
 * Catálogo público de establecimientos de la red comunal.
 *
 * Refleja los centros registrados en el backend (seed de establecimientos)
 * para que las páginas institucionales puedan renderizarse sin depender de
 * la disponibilidad de la API. El formulario de requerimientos y la encuesta
 * siguen usando `services/establecimientos.ts` para obtener los IDs reales.
 */
export interface EstablecimientoPublico {
  slug: string
  nombre: string
  tipo: string
  direccion: string
  comuna: string
  resumen: string
  descripcion: string
  /** Ruta pública de la fotografía de la sede. Si falta, se usa el fallback. */
  imagen?: string
}

export const ESTABLECIMIENTOS_PUBLICOS: EstablecimientoPublico[] = [
  {
    slug: 'padre-las-casas',
    nombre: 'CESFAM Padre Las Casas',
    tipo: 'CESFAM Urbano',
    direccion:
      'Almte. Barroso 365, 4851202 Padre las Casas, Padre las Casas, Araucanía',
    comuna: 'Padre Las Casas',
    imagen: '/images/sede_padre_las_casas.png',
    resumen:
      'Centro de salud familiar urbano de la comuna, parte de la red OIRS del Departamento de Salud Municipal.',
    descripcion:
      'El CESFAM Padre Las Casas forma parte de la red de atención primaria de salud municipal. A través de la OIRS, las personas usuarias pueden presentar solicitudes, reclamos, sugerencias y felicitaciones vinculadas a la atención recibida en este centro.',
  },
  {
    slug: 'las-colinas',
    nombre: 'CESFAM Las Colinas',
    tipo: 'CESFAM Urbano',
    direccion:
      'Manil 130, 4850713 Padre las Casas, Padre las Casas, Araucanía',
    comuna: 'Padre Las Casas',
    imagen: '/images/sede_las_colinas.png',
    resumen:
      'Centro de salud familiar del sector Las Colinas, con atención para vecinos y vecinas de la comuna.',
    descripcion:
      'El CESFAM Las Colinas integra la red comunal de salud municipal de Padre Las Casas. Sus personas usuarias pueden ingresar requerimientos OIRS en línea, así como realizar seguimiento a los casos ya registrados.',
  },
  {
    slug: 'pulmahue',
    nombre: 'CESFAM Pulmahue',
    tipo: 'CESFAM Urbano',
    direccion:
      'Av. La Quebrada 1419, 4851622 Padre las Casas, Padre las Casas, Araucanía',
    comuna: 'Padre Las Casas',
    imagen: '/images/sede_pulmahue.png',
    resumen:
      'Centro de salud familiar del sector Pulmahue, comprometido con una atención cercana y transparente.',
    descripcion:
      'El CESFAM Pulmahue forma parte de la red de establecimientos de salud municipal. La OIRS canaliza las consultas, reclamos y sugerencias de las personas atendidas en este centro, resguardando un proceso claro y trazable.',
  },
  {
    slug: 'conunhuenu',
    nombre: 'CESFAM Conunhuenu',
    tipo: 'CESFAM Urbano',
    direccion:
      'Av. Pulmahue 1300-1398, Padre las Casas, Padre las Casas, Araucanía',
    comuna: 'Padre Las Casas',
    imagen: '/images/sede_conunhuenu.jpg',
    resumen:
      'Centro de salud familiar de la red comunal, ubicado en el sector oriente de Padre Las Casas.',
    descripcion:
      'El CESFAM Conunhuenu es uno de los centros de salud familiar que conforman la red OIRS comunal. Las personas usuarias pueden presentar sus requerimientos en línea y consultar el estado de cada caso con su código de seguimiento.',
  },
]

/**
 * Servicios de la red que aún no cuentan con fotografía propia. Se mantienen
 * fuera de `ESTABLECIMIENTOS_PUBLICOS` para no alterar las opciones del
 * navbar, y se muestran con el fallback visual en las páginas de la red.
 */
const OTROS_ESTABLECIMIENTOS_PUBLICOS: EstablecimientoPublico[] = [
  {
    slug: 'sar-padre-las-casas',
    nombre: 'SAR Padre Las Casas',
    tipo: 'Servicio de Alta Resolutividad',
    direccion: 'Padre Las Casas, Araucanía',
    comuna: 'Padre Las Casas',
    resumen:
      'Servicio de la red comunal que complementa la atención de urgencia y resolución ambulatoria.',
    descripcion:
      'El SAR Padre Las Casas forma parte de la red de salud municipal y complementa la atención de los centros de salud familiar de la comuna. Sus personas usuarias también pueden canalizar consultas, reclamos y sugerencias a través de la OIRS.',
  },
  {
    slug: 'ccr-padre-las-casas',
    nombre: 'Centro Comunitario de Rehabilitación (CCR)',
    tipo: 'Centro Comunitario de Rehabilitación',
    direccion: 'Padre Las Casas, Araucanía',
    comuna: 'Padre Las Casas',
    resumen:
      'Centro de la red comunal orientado a acompañar procesos de rehabilitación en la comunidad.',
    descripcion:
      'El Centro Comunitario de Rehabilitación (CCR) de Padre Las Casas integra la red de salud municipal. La OIRS recibe las consultas, reclamos, sugerencias y felicitaciones relacionadas con la atención entregada en este centro.',
  },
]

/** Red completa para las vistas públicas de establecimientos. */
export const ESTABLECIMIENTOS_RED: EstablecimientoPublico[] = [
  ...ESTABLECIMIENTOS_PUBLICOS,
  ...OTROS_ESTABLECIMIENTOS_PUBLICOS,
]

/** Busca un establecimiento público por su identificador de URL. */
export function buscarEstablecimientoPorSlug(
  slug: string | undefined,
): EstablecimientoPublico | undefined {
  if (!slug) return undefined
  return ESTABLECIMIENTOS_RED.find((item) => item.slug === slug)
}
