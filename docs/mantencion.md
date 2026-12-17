# Plan de mantención — Sistema OIRS

Este documento describe el plan de mantención **preventiva, correctiva,
adaptativa y evolutiva** del Sistema OIRS (Departamento de Salud Municipal de
Padre Las Casas), alineado con la Ley N° 20.584, la Ley N° 19.880 y la Ley
N° 21.719 de protección de datos personales (vigente desde el 1 de diciembre
de 2026, en reemplazo del régimen de la Ley N° 19.628).

El plan combina responsabilidades **operativas** (tareas periódicas sobre la
infraestructura) y **evolutivas** (cambios en el software). En cada sección se
indica qué parte ya existe en el repositorio (`Estado: implementado`) y qué
parte es una tarea o mejora pendiente (`Estado: por implementar`).

## Arquitectura sujeta a mantención

```text
Navegador ──> web (Nginx + TLS/Certbot) ──> backend (FastAPI/Uvicorn) ──> PostgreSQL (Supabase)
```

- `docker-compose.yml`: servicios `backend` y `web`, y `certbot` como perfiles
  de herramienta.
- `frontend/nginx/`: plantillas HTTP/HTTPS, CSP y cabeceras de seguridad.
- `scripts/tls-init.sh` y `scripts/tls-renew.sh`: emisión y renovación TLS.
- Base de datos administrada en Supabase; el esquema se gestiona con Alembic
  (`alembic/versions/`).
- No hay servidor de aplicación con estado propio: la sesión se mantiene con
  JWT firmados (`SECRET_KEY`), lo que permite aumentar `WEB_CONCURRENCY` o
  levantar réplicas del backend (con `RUN_MIGRATIONS=false` y una sola
  ejecución de migraciones).

## 1. Mantención preventiva

Frecuencia mensual o trimestral, según la tarea. Objetivo: evitar fallas antes
de que afecten el servicio.

| Tarea | Frecuencia | Cómo se ejecuta | Estado |
|---|---|---|---|
| Revisar estado de contenedores y healthchecks | Mensual | `docker compose ps`; `curl -i https://<DOMAIN>/health` | Implementado (herramientas) / proceso manual |
| Revisar logs y rotación de logs de Docker | Mensual | `docker compose logs --tail=100 backend web`; configurar rotación en el daemon de Docker | Herramientas disponibles / configuración operativa |
| Renovar certificados TLS | Diaria (automática) | Cron con `scripts/tls-renew.sh >> /var/log/cesfam-tls.log 2>&1` (ver `docs/despliegue.md`, sección 7.4) | Implementado (`scripts/tls-renew.sh`) / requiere cron en la EC2 |
| Verificar DNS y redirección HTTP → HTTPS | Trimestral | `nslookup <DOMAIN>`; `curl -I http://<DOMAIN>` | Implementado (Nginx) / proceso manual |
| Auditar dependencias Python y Node | Mensual y antes de cada despliegue | `sh scripts/audit.sh` | Implementado (`scripts/audit.sh`, `pip-audit` en `requirements-dev.txt`, script `npm audit` en `frontend/package.json`) |
| Actualizar dependencias | Trimestral o ante vulnerabilidad | Actualizar `requirements*.txt` / `package.json`, ejecutar pruebas y reconstruir con `docker compose up -d --build` | Proceso manual documentado |
| Respaldar la base de datos antes de actualizar | Antes de cada despliegue | Mecanismo del proveedor (Supabase) indicado en `docs/despliegue.md`, sección 6 | Proceso operativo del proveedor (no automatizado en el repo) |
| Probar restauración de un respaldo | Trimestral | Restaurar en un proyecto/base de prueba y verificar login, requerimientos y encuestas | Por implementar (procedimiento operativo) |
| Revisar `DOCS_ENABLED=false` y puertos expuestos en producción | Trimestral | `docker compose ps`; variables del `.env` en la EC2 | Implementado (configuración) / proceso manual |

> El backend responde **503** con `Retry-After` si Supabase no está disponible
> y se recupera solo al volver la base (ver `docs/despliegue.md`, sección 8).
> Esto no reemplaza respaldos ni pruebas de restauración.

## 2. Mantención correctiva

Atención de fallas según su criticidad.

| Tipo | Ejemplos | Plazo objetivo (SLA propuesto) | Procedimiento |
|---|---|---|---|
| Crítica | Sitio caído, backend unhealthy, base de datos inaccesible, sospecha de incidente de seguridad | Atención inmediata (horario hábil) / mismo día | Revisar `/health`, `docker compose ps` y logs; seguir el diagnóstico de `docs/despliegue.md` (secciones 8 y 9); escalar a Supabase si aplica |
| Mayor | Error que impide crear o responder requerimientos, falla de login para un perfil | Jornada hábil siguiente | Reproducir, revisar logs del backend, corregir, agregar prueba de regresión y desplegar |
| Menor | Error visual, texto incorrecto, lentitud puntual | Próxima ventana de cambios | Registrar en backlog, corregir y desplegar con el flujo habitual |

- Toda corrección debe incluir análisis de causa raíz cuando la falla sea
  crítica o mayor.
- Los cambios se despliegan con `git pull` y `docker compose up -d --build`
  (ver `docs/despliegue.md`, sección 6).
- **Estado:** el soporte y los SLA son un compromiso operativo del equipo
  responsable; aún no existe un registro formal de incidentes en el repo.

## 3. Mantención adaptativa

Frecuencia semestral o ante cambios normativos. Objetivo: mantener el sistema
alineado con la normativa y con la operación de los centros de salud.

| Tarea | Frecuencia | Referencia en el repositorio | Estado |
|---|---|---|---|
| Actualizar feriados legales chilenos | Semestral / al inicio de cada año | `backend/core/feriados.py`: feriados fijos, trasladables (Ley N° 19.668), Semana Santa, Día Nacional de los Pueblos Indígenas y listas `FERIADOS_ESPECIALES` / `FERIADOS_REEMPLAZADOS` | Implementado (calendario cargado hasta 2035 para el solsticio); actualización anual es tarea manual |
| Mantener cálculo de plazo legal de 15 días hábiles | Permanente | `backend/services/requerimiento_oirs_service.py` (`DIAS_HABILES_PLAZO = 15`, Ley N° 20.584) y `backend/core/feriados.py` | Implementado |
| Incorporar nuevos centros de salud | Cuando corresponda | Tabla `establecimiento` y endpoints en `backend/api/v1/endpoints/establecimientos.py`; gestión desde la interfaz de administración | Implementado (vía aplicación) |
| Ajustar roles y permisos | Cuando corresponda | Tabla `rol` y RBAC (`backend/services/authz.py`, `backend/api/v1/endpoints/roles.py`) | Implementado |
| Adecuar protección de datos personales (Ley N° 21.719) | Semestral / ante cambios | Encuesta de satisfacción anónima en JSONB (`backend/db/models/encuesta_satisfaccion.py`, `docs/diccionario_datos.md`); auditoría append-only (`auditoria_log`) | Parcial: la encuesta es anónima y no referencia a `usuario`; revisar política de privacidad, retención y avisos al titular |
| Revisar normativa de transparencia y plazos (Ley N° 19.880) | Semestral | Plazos y estados de requerimientos OIRS | Implementado en la lógica de negocio; revisión normativa es tarea del equipo |

## 4. Mantención evolutiva y escalamiento

Frecuencia según planificación del equipo. Objetivo: incorporar mejoras y
preparar el crecimiento del servicio.

| Tarea | Descripción | Estado |
|---|---|---|
| Analítica sobre datos documentales (JSONB) | Índice GIN `idx_gin_encuesta_datos` y consultas con `jsonb_each_text` para el reporte/exportación de encuestas (`backend/db/repositories/encuesta_satisfaccion_repo.py`) | Implementado (reportes y exportación CSV) |
| Analítica avanzada / tableros adicionales | Nuevos indicadores sobre encuestas y requerimientos | Por implementar (línea evolutiva) |
| Alertas automáticas de vencimiento | Avisos al acercarse `fecha_limite` de un requerimiento | Por implementar (hoy existen métricas de vencidos y visualización de `fecha_limite`, sin scheduler ni notificaciones) |
| Escalamiento horizontal del backend | Ejecutar más de una réplica de Uvicorn/Nginx y postgres del proveedor; el backend no guarda sesión en memoria | Posible con `WEB_CONCURRENCY`; requiere `RUN_MIGRATIONS=false` y ejecutar migraciones una sola vez; no está probado en operación multi-réplica |
| Escalamiento vertical | Aumentar recursos de la instancia EC2 o del plan de Supabase | Proceso operativo del proveedor |
| Mejoras de accesibilidad y experiencia de usuario | Revisión periódica del frontend | Por implementar (mejora continua) |

## 5. Responsabilidades y evidencias

- **Responsable de operación:** administrador del sistema / equipo TI del
  Departamento de Salud Municipal.
- **Responsable de desarrollo:** equipo del proyecto OIRS.
- **Evidencias sugeridas:** salida de `sh scripts/audit.sh`, registro de
  renovación TLS (`/var/log/cesfam-tls.log`), confirmación de respaldo de
  Supabase antes de cada despliegue y registro de incidentes/cambios.

## 6. Comandos de referencia

```bash
# Estado del despliegue
docker compose ps
curl -i https://<DOMAIN>/health

# Auditoría de dependencias
sh scripts/audit.sh

# Renovación TLS (normalmente vía cron)
sh scripts/tls-renew.sh
```
