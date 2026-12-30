# CESFAM OIRS · Padre Las Casas

Sistema web para gestionar solicitudes ciudadanas de **OIRS** (Oficina de
Información, Reclamos y Sugerencias) de la red de salud de Padre Las Casas.

El proyecto permite que las personas ingresen solicitudes, reclamos,
sugerencias o felicitaciones desde un portal público, consulten el estado
mediante un código de seguimiento y completen una encuesta de satisfacción.
El personal autorizado puede administrar requerimientos, establecimientos,
usuarios y roles, responder solicitudes, revisar auditoría y consultar
métricas desde un panel protegido.

## Qué se construyó

- Portal público para ingresar y consultar requerimientos.
- Panel interno para funcionarios y administradores.
- API REST versionada para autenticación, usuarios, roles,
  establecimientos, requerimientos, encuestas y auditoría.
- Modelo relacional en PostgreSQL con control de acceso basado en roles
  (RBAC), trazabilidad y almacenamiento de respuestas.
- Flujo de recuperación de contraseña y envío de correos.
- Contenedores Docker para backend y frontend, con Nginx y soporte opcional
  de TLS mediante Let's Encrypt.
- Pruebas unitarias e integración para validar reglas de negocio y endpoints.

## Problema que resuelve

Centraliza y ordena la recepción, clasificación, seguimiento y respuesta de
requerimientos ciudadanos. Reduce el manejo de solicitudes dispersas y
ofrece trazabilidad sobre estados, responsables, plazos y acciones realizadas.

El sistema considera un plazo objetivo de 15 días hábiles para los
requerimientos y distingue distintos niveles de acceso según el rol y la sede
del usuario.

## Stack tecnológico

### Frontend

- React 19
- TypeScript
- Vite 8
- React Router
- Tailwind CSS 4
- Axios

### Backend

- Python
- FastAPI
- SQLAlchemy async
- Pydantic
- Alembic
- JWT
- Argon2

### Base de datos

- PostgreSQL
- Modelo relacional con tablas para roles, usuarios, establecimientos,
  requerimientos, auditoría, encuestas y recuperación de contraseñas.

### Infraestructura y calidad

- Docker y Docker Compose
- Nginx
- Let's Encrypt/Certbot
- Pytest
- Oxlint

## Arquitectura

```text
Navegador
   |
   | HTTP/HTTPS
   v
Nginx (frontend y proxy /api)
   |
   +--> Frontend React
   |
   +--> API FastAPI
          |
          +--> PostgreSQL
```

El frontend se sirve desde Nginx. Las solicitudes `/api` se proxyfican hacia
el backend y este se comunica con PostgreSQL mediante SQLAlchemy asíncrono.

## Funcionalidades principales

- Creación pública de solicitudes con datos opcionales del solicitante.
- Seguimiento público mediante código de referencia.
- Estados de requerimiento: Ingresado, En Proceso, Respondido, Cerrado y
  Rechazado.
- Respuesta y cambio de estado por personal autorizado.
- Gestión de establecimientos, usuarios y roles.
- Autenticación JWT y autorización por rol.
- Auditoría de acciones administrativas.
- Encuestas de satisfacción.
- Métricas y resumen de reclamos.
- Recuperación de contraseña.
- Límites de intentos de acceso y solicitudes públicas.

## Estructura del proyecto

```text
backend/
  api/v1/           Endpoints, schemas y router de la API
  core/             Configuración, seguridad y reglas compartidas
  db/models/        Modelos SQLAlchemy
  db/repositories/  Acceso a datos
  db/scripts/       Utilidades de base de datos
  services/         Reglas de negocio
  main.py           Punto de entrada de FastAPI
frontend/
  src/
    components/     Componentes reutilizables
    features/       Módulos de autenticación y requerimientos
    layouts/        Layouts públicos y privados
    pages/          Páginas públicas y del panel
    services/       Clientes HTTP
tests/
  unitarios/        Pruebas sin base de datos
  integracion/      Pruebas sobre PostgreSQL
alembic/            Migraciones de base de datos
docker-compose.yml  Orquestación de backend y frontend
```

## Requisitos

- Python 3.11 o compatible
- Node.js 20 o superior
- PostgreSQL
- Docker y Docker Compose (opcional, recomendado para despliegue)

## Configuración local

### 1. Backend

Crear y activar un entorno virtual:

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
```

Crear el archivo `.env` en la raíz. Puede partir de
[.env.docker.example](.env.docker.example) y completar al menos:

```dotenv
DATABASE_URL_POSTGRES=postgresql+asyncpg://usuario:clave@host:5432/base
SECRET_KEY=una-clave-larga-y-aleatoria
DOCS_ENABLED=true
EMAIL_BACKEND=console
```

Aplicar migraciones:

```bash
alembic upgrade head
```

Iniciar la API:

```bash
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

La API queda disponible en `http://127.0.0.1:8000/api/v1`.

### 2. Frontend

```bash
cd frontend
npm install
copy .env.example .env
npm run dev
```

La aplicación queda disponible en `http://localhost:5173`. En desarrollo,
Vite proxyfica `/api` hacia `http://localhost:8000`.

## Ejecución con Docker

Copiar la configuración de ejemplo y ajustar sus valores:

```bash
copy .env.docker.example .env
docker compose up --build
```

Por defecto la aplicación se expone en HTTP en el puerto 80. El despliegue
con TLS requiere configurar `DOMAIN`, `CERTBOT_EMAIL` y `TLS_ENABLED=true`,
además de preparar los volúmenes y certificados indicados por los scripts del
proyecto.

> La configuración incluida espera que PostgreSQL sea externo. Docker Compose
> no levanta una instancia local de la base de datos.

## Migraciones

La fuente de verdad del esquema es Alembic:

```bash
alembic upgrade head
alembic downgrade -1
```

Los scripts SQL históricos se mantienen como referencia; se recomienda usar
las migraciones de Alembic para crear o actualizar el esquema.

## Pruebas

Instalar las dependencias de desarrollo y ejecutar todas las pruebas:

```bash
pip install -r requirements-dev.txt
pytest
```

Las pruebas unitarias no requieren una base de datos:

```bash
pytest tests/unitarios
```

Las pruebas de integración usan PostgreSQL. Consulte
[tests/README.md](tests/README.md) para levantar la base desechable y ejecutar
esas pruebas de forma segura.

Comandos útiles del frontend:

```bash
cd frontend
npm run typecheck
npm run lint
npm run build
```

## Seguridad

- Contraseñas almacenadas como hash Argon2.
- Autenticación mediante JWT.
- Validación de versiones de token para invalidar sesiones tras cambios de
  contraseña.
- Control de acceso por roles y alcance por establecimiento.
- Límites de intentos de login y solicitudes públicas.
- Cabeceras de seguridad y configuración CSP en Nginx.
- Variables sensibles fuera del código mediante archivos de entorno.
- Respuestas de error que no exponen detalles internos.

## Rol de contribución

Mi participación en este proyecto abarca:

- Diseño del modelo de datos relacional y de sus restricciones.
- Desarrollo de una API REST con FastAPI.
- Implementación de autenticación, autorización RBAC y reglas de negocio.
- Desarrollo del portal público y del panel interno.
- Configuración de Docker, Nginx y despliegue con soporte TLS.
- Definición de pruebas unitarias e integración.
- Documentación técnica y configuración del proyecto.

## Estado del proyecto

Proyecto funcional con backend, frontend, base de datos, migraciones,
contenedores y pruebas. Antes de un despliegue real se debe configurar
correctamente PostgreSQL, secretos, dominio, TLS, correo y variables de
entorno de producción.

## Licencia

Agregar aquí la licencia correspondiente al proyecto antes de distribuirlo
públicamente.
