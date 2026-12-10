# Despliegue con Docker + Nginx

Esta configuración levanta dos contenedores:

```text
web (Nginx)  ──>  backend (FastAPI/Uvicorn)  ──>  PostgreSQL en la nube
```

- **web** sirve el frontend compilado y hace proxy de `/api/` al backend.
- **backend** ejecuta FastAPI con Uvicorn.
- **PostgreSQL** sigue siendo el servicio administrado de la nube; no se
  incluye un contenedor de base de datos.

Solo se publica el puerto de Nginx. El backend queda accesible únicamente
dentro de la red de Docker.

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
| `HTTP_PORT` | Puerto público de Nginx, por defecto `80` |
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

Abrir `http://localhost` o `http://localhost:${HTTP_PORT}`.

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

## 7. HTTPS

La configuración incluida sirve HTTP en el puerto `80`. Para un entorno
público se debe agregar TLS, por ejemplo:

- Terminar HTTPS en este mismo Nginx, montando certificados y agregando un
  `server` en el puerto `443` con redirección desde `80`.
- O colocar un proxy inverso delante (Caddy, Traefik, Nginx del host) que
  termine TLS y reenvíe a `http://localhost:80`.

Para datos de salud y solicitudes ciudadanas, HTTPS debe considerarse
obligatorio fuera de una red interna de confianza.

Nginx ya envía `Strict-Transport-Security`, `Content-Security-Policy` y
`Permissions-Policy` en todas las respuestas. HSTS solo surte efecto cuando el
sitio se sirve por HTTPS, por lo que el terminador TLS debe quedar delante de
Nginx. Si `VITE_API_URL` apunta a un origen distinto del frontend, ese origen
debe agregarse a `connect-src` en la CSP.

## 8. Notas de operación

### Pool de conexiones

El backend configura `pool_size=5` y `max_overflow=10` por proceso. Cada worker
de Uvicorn crea su propio pool. Si se aumenta `WEB_CONCURRENCY`, hay que
considerar el límite de conexiones del proveedor de base de datos.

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

FastAPI expone su documentación a través de Nginx (que solo reenvía `/api/`):

- Swagger UI: `http://localhost/api/v1/docs` (o `http://localhost/docs`)
- ReDoc: `http://localhost/api/v1/redoc` (o `http://localhost/redoc`)
- Esquema OpenAPI: `http://localhost/api/v1/openapi.json`

El botón **Authorize** de Swagger usa `POST /api/v1/auth/login`. Las rutas
cortas `/docs`, `/redoc` y `/openapi.json` redirigen a las anteriores.

Si en producción no se desean exponer, se pueden desactivar en
`backend/main.py` pasando `docs_url=None`, `redoc_url=None` y
`openapi_url=None` al crear la aplicación.

## 9. Diagnóstico rápido

| Síntoma | Revisión |
|---|---|
| Nginx responde `502` | `docker compose logs backend`; backend unhealthy o migración fallida |
| `relation ... does not exist` | Ejecutar migraciones |
| `port is already allocated` | Cambiar `HTTP_PORT` en `.env` |
| Error de conexión a la base | Revisar `DATABASE_URL_POSTGRES`, SSL y acceso saliente |
| No inicia el backend | `docker compose logs backend`; validar `SECRET_KEY` y migraciones |
| Entrada `/api/` devuelve 404 | Confirmar que la ruta empieza con `/api/v1` |
| El frontend muestra 404 al recargar | Revisar `try_files ... /index.html` en `frontend/nginx.conf` |
| IP incorrecta en auditoría | Confirmar que se usa Nginx y no se publicó el backend directamente |
