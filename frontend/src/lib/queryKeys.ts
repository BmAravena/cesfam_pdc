/** Claves únicas de caché para las consultas del panel. */
export const queryKeys = {
  establecimientos: 'establecimientos',
  perfil: 'perfil',
  roles: 'roles',
  aniosRequerimientos: 'requerimientos:anios',
  resumenRequerimientos: (anio: number | '') =>
    `requerimientos:resumen:${anio}`,
  requerimientos: (
    estado: string,
    establecimientoId: number | '',
    anio: number | '',
  ) => `requerimientos:lista:${estado}:${establecimientoId}:${anio}`,
  reclamos: (anio: number | '') => `requerimientos:reclamos:${anio}`,
  estadisticas: (establecimientoId: number | '', anio: number | '') =>
    `metricas:estadisticas:${establecimientoId}:${anio}`,
  encuestas: (establecimientoId: number | '', anio: number | '') =>
    `encuestas:reportes:${establecimientoId}:${anio}`,
  usuarios: (incluirInactivos: boolean) =>
    `usuarios:lista:${incluirInactivos}`,
  auditoria: (
    establecimientoId: number | '',
    accion: string,
    limite: number,
  ) => `auditoria:${establecimientoId}:${accion}:${limite}`,
} as const
