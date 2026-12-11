# Despliegue con Docker + Nginx

Esta configuración levanta dos contenedores:

```text
web (Nginx + TLS)  ──>  backend (FastAPI/Uvicorn)  ──>  PostgreSQL en la nube
```

- **web** sirve el frontend compilado, hace proxy de `/api/` y termina TLS
  con el certificado emitido por Certbot.
- **backend** ejecuta FastAPI con Uvicorn.
- **PostgreSQL** sigue siendo el servicio administrado de la nube; no se
  incluye un contenedor de base de datos.

Solo se publican los puertos 80 y 443 de Nginx. El backend queda accesible
únicamente dentro de la red de Docker.

## 1. Requisitos

- Docker Engine o Docker Desktop.
- Docker Compose v2.
- Acceso de red a la base de datos en la nube.
- Un archivo `.env` con las credenciales.

## 2. Configurar variables

Copiar el ejemplo y completar los valores reales:

```bash
cp .env.docker.example .env
```

En Windows PowerShell:

```powershell
Copy-Item .env.docker.example .env
```

Si ya existe un `.env` con las credenciales reales, **no lo reemplaces**:
conserva tus valores actuales. Las variables opcionales tienen valores por
defecto en `docker-compose.yml`, así que no es obligatorio agregarlas.

Variables principales:

| Variable | Uso |
|---|---|
| `DATABASE_URL_POSTGRES` | URL de PostgreSQL en la nube |
| `SECRET_KEY` | Firma de los JWT; debe ser única y secreta |
| `DATABASE_ECHO` | `true` solo para depurar SQL |
| `LOG_LEVEL` | Nivel de logging de la aplicación (defecto `INFO`) |
| `DOCS_ENABLED` | Habilita Swagger/ReDoc/OpenAPI (defecto `false`) |
| `DB_POOL_PRE_PING` | Descarta conexiones muertas antes de usarlas (defecto `true`) |
| `DB_UNAVAILABLE_RETRY_AFTER` | Segundos de `Retry-After` en respuestas 503 (defecto `30`) |
| `MIGRATION_MAX_INTENTOS` | Reintentos de `alembic upgrade head` al arrancar (defecto `10`) |
| `MIGRATION_RETRY_SEGUNDOS` | Espera entre reintentos de migración (defecto `5`) |
| `HTTP_PORT` | Puerto público HTTP de Nginx, por defecto `80` |
| `HTTPS_PORT` | Puerto público HTTPS de Nginx, por defecto `443` |
| `TLS_ENABLED` | Activa TLS en Nginx (`true` en producción, `false` en local) |
| `DOMAIN` | Dominio del certificado, sin `https://` ni barra final |
| `CERTBOT_EMAIL` | Correo de contacto para Let's Encrypt |
| `RUN_MIGRATIONS` | Aplica `alembic upgrade head` al arrancar |
| `WEB_CONCURRENCY` | Workers de Uvicorn, por defecto `1` |
| `FORWARDED_ALLOW_IPS` | IPs de proxy confiables para `X-Forwarded-For` |
| `LOGIN_MAX_INTENTOS_EMAIL` | Fallos permitidos por correo antes de bloquear (defecto `5`; `0` desactiva) |
| `LOGIN_MAX_INTENTOS_IP` | Fallos permitidos por IP antes de bloquear (defecto `50`; `0` desactiva) |
| `LOGIN_VENTANA_MINUTOS` | Ventana de conteo y duración del bloqueo (defecto `15`) |
| `LOGIN_RETENCION_HORAS` | Retención de los registros de intento (defecto `24`) |
| `VITE_API_URL` | URL de API compilada en el frontend |
| `EMAIL_DNS_TIMEOUT` | Segundos de espera por consulta DNS (por defecto `3.0`) |
| `EMAIL_DNS_CACHE_TTL` | Segundos que se cachea el resultado por dominio (por defecto `3600`) |
| `EMAIL_VERIFICACION_FAIL_OPEN` | `true` permite crear usuarios si DNS falla transitoriamente; por defecto `false` (fail-closed) |
| `EMAIL_BACKEND` | `console` imprime el enlace de recuperación en el log; `smtp` lo envía por correo |
| `FRONTEND_URL` | URL pública del frontend para armar el enlace de recuperación |
| `EMAIL_FROM` | Remitente visible de los correos |
| `SMTP_HOST` / `SMTP_PORT` | Servidor SMTP (Gmail: `smtp.gmail.com` / `587`) |
| `SMTP_USER` / `SMTP_PASSWORD` | Cuenta y contraseña de aplicación del remitente |
| `SMTP_STARTTLS` | `true` para el puerto 587 |
| `PASSWORD_RESET_EXPIRE_MINUTES` | Vigencia del enlace de recuperación (por defecto `30`) |
| `PASSWORD_RESET_COOLDOWN_SECONDS` | Espera mínima entre solicitudes del mismo usuario (por defecto `60`) |

La recuperación de contraseña envía solo un enlace con un token de un solo
uso; nunca la contraseña. Con `EMAIL_BACKEND=console` el enlace aparece en el
log del backend, útil para desarrollo o si falla la red durante una demo.

La verificación de dominios de correo de cuentas internas requiere que el
contenedor pueda resolver DNS (MX/A). Si hay una caída de DNS en el entorno,
`EMAIL_VERIFICACION_FAIL_OPEN=true` evita bloquear el alta de usuarios; es un
interruptor temporal, no el comportamiento recomendado.

El archivo `.env` está ignorado por Git y no se copia dentro de las imágenes.

Para generar una clave secreta:

```bash
openssl rand -hex 32
```

## 3. Construir y levantar

```bash
docker compose build
docker compose up -d
```

Comprobar el estado:

```bash
docker compose ps
```

Ver logs:

```bash
docker compose logs -f backend
docker compose logs -f web
```

Abrir `http://localhost` (con `TLS_ENABLED=false`) o
`https://<DOMAIN>` (con `TLS_ENABLED=true`).

## 4. Migraciones

Con `RUN_MIGRATIONS=true`, el entrypoint ejecuta automáticamente:

```bash
python -m alembic upgrade head
```

al iniciar el contenedor del backend.

Para un despliegue controlado, o si se levantan varias réplicas:

1. Poner `RUN_MIGRATIONS=false` en `.env`.
2. Ejecutar las migraciones una sola vez:

```bash
docker compose exec backend python -m alembic upgrade head
```

No conviene ejecutar migraciones simultáneamente desde varias réplicas.

## 5. Crear el administrador inicial

La API exige un administrador ya existente, por lo que el primer usuario se
crea con el script interno:

```bash
docker compose exec -it backend python -m backend.db.scripts.seed_admin \
  --email admin@cesfam.cl \
  --nombre "Administrador OIRS" \
  --rut 11111111-1
```

La contraseña se solicita de forma interactiva.

## 6. Actualizar una instalación

```bash
git pull
docker compose up -d --build
```

El nuevo backend aplica las migraciones pendientes al arrancar, salvo que
`RUN_MIGRATIONS=false`.

Antes de actualizar en producción se recomienda respaldar la base de datos
según el mecanismo del proveedor.

## 7. HTTPS con Nginx + Certbot (Let's Encrypt)

La configuración tiene dos modos, controlados desde `.env`:

- `TLS_ENABLED=false`: Nginx sirve HTTP en el puerto 80 (desarrollo local o
  red interna de confianza).
- `TLS_ENABLED=true`: Nginx sirve HTTPS en el puerto 443 y redirige 80 → 443.
  El certificado lo emite y renueva Certbot mediante el desafío HTTP-01.

### 7.1 Requisitos

- Un subdominio gratuito de DuckDNS apuntando a la Elastic IP de la EC2.
- Puertos 80 y 443 abiertos en el Security Group.
- Variables en `.env`:

```env
TLS_ENABLED=true
DOMAIN=cesfam-pdc.duckdns.org
CERTBOT_EMAIL=correo@institucion.cl
HTTP_PORT=80
HTTPS_PORT=443
FRONTEND_URL=https://cesfam-pdc.duckdns.org
```

`DOMAIN` debe ir **sin** `https://` y **sin** barra final.

### 7.2 Configurar DuckDNS

1. Crear la cuenta y el subdominio en https://www.duckdns.org.
2. Asociar la IP pública de la EC2 (idealmente una Elastic IP).
3. Verificar la resolución:

```bash
nslookup cesfam-pdc.duckdns.org
```

### 7.3 Primera emisión del certificado

1. Levantar el stack:

```bash
docker compose up -d --build
```

Nginx arranca en **modo bootstrap**: solo responde el desafío ACME y redirige
el resto a HTTPS.

2. Emitir el certificado:

```bash
sh scripts/tls-init.sh
```

O manualmente:

```bash
docker compose run --rm certbot certonly \
  --webroot -w /var/www/certbot \
  -d cesfam-pdc.duckdns.org \
  --email correo@institucion.cl \
  --agree-tos --non-interactive
docker compose restart web
```

3. Verificar:

```bash
curl -I https://cesfam-pdc.duckdns.org
curl -I http://cesfam-pdc.duckdns.org   # debe redirigir a HTTPS
```

Para pruebas, usar el entorno staging de Let's Encrypt y evitar límites de
emisión:

```bash
sh scripts/tls-init.sh --staging
```

Después se repite sin `--staging` para obtener el certificado real.

### 7.4 Renovación automática

Certbot renueva cuando faltan menos de 30 días. Programar una tarea diaria:

```bash
crontab -e
```

```cron
0 3 * * * cd /opt/cesfam_pdc && sh scripts/tls-renew.sh >> /var/log/cesfam-tls.log 2>&1
```

El script renueva (si corresponde) y recarga Nginx sin cortar el servicio.

### 7.5 Seguridad del despliegue

- Security Group: 443 abierto al público; 80 para ACME y redirección; 22
  restringido a la IP de administración.
- Nunca publicar el puerto 8000 del backend.
- `DOCS_ENABLED=false` en producción.
- HSTS, CSP y Permissions-Policy se envían desde Nginx.
- Si `VITE_API_URL` apunta a otro origen, agregarlo a `connect-src` en la CSP.

### 7.6 Diagnóstico

| Síntoma | Revisión |
|---|---|
| Certbot no valida el dominio | DNS apunta a la IP correcta y el puerto 80 es accesible |
| Nginx responde 502 tras emitir | Revisar `docker compose logs web` y los archivos en `/etc/letsencrypt/live/$DOMAIN` |
| El sitio sigue en HTTP | Confirmar `TLS_ENABLED=true` y reiniciar `web` |
| Error de límite de Let's Encrypt | Usar `--staging` durante las pruebas |

## 8. Notas de operación

### Pool de conexiones

El backend configura `pool_size=5` y `max_overflow=10` por proceso. Cada worker
de Uvicorn crea su propio pool. Si se aumenta `WEB_CONCURRENCY`, hay que
considerar el límite de conexiones del proveedor de base de datos.

Con `DB_POOL_PRE_PING=true` (por defecto), SQLAlchemy verifica cada conexión
antes de entregarla. Cuesta un round-trip por request, pero evita el primer
error después de un corte de red o del pooler de Supabase.

### Caída de la base de datos

Si Supabase deja de responder, el comportamiento esperado es:

1. El frontend sigue cargando: Nginx sirve los archivos estáticos de React.
2. `GET /health` responde **503** con `database: unavailable`.
3. Los endpoints que usan la base responden **503** con un mensaje claro y la
   cabecera `Retry-After` (no un 500 genérico). Esto incluye el caso de
   Supabase pausado, que responde con `InternalError (ENOTFOUND) tenant/user
   ... not found` en lugar de un error de conexión típico.
4. El frontend muestra el aviso global "Servicio temporalmente no disponible"
   y un botón para reintentar. El mensaje al usuario no expone detalles de
   infraestructura; el detalle técnico queda solo en los logs del backend.
5. El backend no se reinicia y, cuando la base vuelve, se recupera solo: el
   pool descarta las conexiones muertas y las nuevas peticiones funcionan.
6. Si la caída ocurre al arrancar, el entrypoint reintenta `alembic upgrade
   head` según `MIGRATION_MAX_INTENTOS` y `MIGRATION_RETRY_SEGUNDOS` antes de
   fallar.

Para diagnosticar:

```bash
docker compose ps                 # backend/web en estado healthy/unhealthy
docker compose logs --tail=100 backend
curl -i http://localhost/health   # 200 ok o 503 database: unavailable
```

Revisar también el estado del proyecto en Supabase y la conectividad saliente
de la instancia EC2 hacia el puerto de la base.

### IP de auditoría

La auditoría y los requerimientos guardan `request.client.host`. Nginx envía
`X-Forwarded-For`, y Uvicorn arranca con `--proxy-headers`, por lo que se
registra la IP real del cliente.

No publicar el puerto `8000` del backend: `FORWARDED_ALLOW_IPS=*` confía en las
cabeceras del proxy interno.

### Logs de Docker

Los logs quedan disponibles con `docker compose logs`. Si el volumen de logs
crece demasiado, configurar rotación en el daemon de Docker o en el servicio
de Compose.

### Reinicio del backend

Nginx usa el resolver interno de Docker y vuelve a resolver el nombre
`backend`, por lo que no debería quedar apuntando a una IP antigua cuando el
contenedor se recrea.

### Documentación técnica

La documentación se controla con la variable `DOCS_ENABLED` del `.env`:

- `DOCS_ENABLED=true` → Swagger UI, ReDoc y esquema OpenAPI disponibles.
- `DOCS_ENABLED=false` → las tres rutas responden **404**.

Con la documentación activa:

- Swagger UI: `http://localhost/api/v1/docs` (o `http://localhost/docs`)
- ReDoc: `http://localhost/api/v1/redoc` (o `http://localhost/redoc`)
- Esquema OpenAPI: `http://localhost/api/v1/openapi.json`

El botón **Authorize** de Swagger usa `POST /api/v1/auth/login`. Las rutas
cortas `/docs`, `/redoc` y `/openapi.json` redirigen a las anteriores.

Para cambiar el valor:

1. Editar `DOCS_ENABLED` en el `.env` de la raíz del proyecto (local o EC2).
2. Recrear el backend para que lea la nueva variable:
   ```bash
   docker compose up -d --force-recreate backend
   ```

En producción se recomienda `DOCS_ENABLED=false`. Si el tribunal necesita ver
la documentación en la EC2, se puede dejar en `true` pero protegida con
Basic Auth en Nginx y siempre sobre HTTPS.

## 9. Diagnóstico rápido

| Síntoma | Revisión |
|---|---|
| Nginx responde `502` | `docker compose logs backend`; backend unhealthy o migración fallida |
| La API responde `503` | Base de datos no disponible; revisar `/health` y el estado de Supabase |
| `relation ... does not exist` | Ejecutar migraciones |
| `port is already allocated` | Cambiar `HTTP_PORT` en `.env` |
| Error de conexión a la base | Revisar `DATABASE_URL_POSTGRES`, SSL y acceso saliente |
| No inicia el backend | `docker compose logs backend`; validar `SECRET_KEY` y migraciones |
| Entrada `/api/` devuelve 404 | Confirmar que la ruta empieza con `/api/v1` |
| El frontend muestra 404 al recargar | Revisar `try_files ... /index.html` en `frontend/nginx/snippets/app-locations.conf` |
| IP incorrecta en auditoría | Confirmar que se usa Nginx y no se publicó el backend directamente |
