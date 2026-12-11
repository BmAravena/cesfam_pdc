from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path
from typing import Literal

BASE_DIR = Path(__file__).resolve().parent.parent.parent

class Settings(BaseSettings):
    # general information
    PROJECT_NAME: str = "Cesfam PDC API"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    LOG_LEVEL: str = "INFO"
    # Habilita Swagger UI, ReDoc y el esquema OpenAPI. Por defecto queda
    # desactivado (seguro para producción); en desarrollo se activa con
    # DOCS_ENABLED=true en el .env.
    DOCS_ENABLED: bool = False

    # database settings
    DATABASE_URL_POSTGRES: str
    DATABASE_ECHO: bool = False  # True para ver el SQL generado en consola
    # Descarta conexiones muertas antes de usarlas. Cuesta un round-trip por
    # request, pero evita el primer error tras un corte de red o del pooler.
    DB_POOL_PRE_PING: bool = True
    # Segundos que el cliente debe esperar antes de reintentar cuando la base
    # no responde (cabecera Retry-After de las respuestas 503).
    DB_UNAVAILABLE_RETRY_AFTER: int = 30

    # security settings
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # Mitigación de fuerza bruta en el login: máximo de fallos por correo y
    # por IP dentro de la ventana, y retención de los registros de intento.
    LOGIN_MAX_INTENTOS_EMAIL: int = 5
    # Un umbral de 0 desactiva esa dimensión. La IP se deja más holgada
    # porque varios funcionarios pueden compartir la salida a Internet.
    LOGIN_MAX_INTENTOS_IP: int = 50
    LOGIN_VENTANA_MINUTOS: int = 15
    LOGIN_RETENCION_HORAS: int = 24

    # email domain verification (MX/A) for internal accounts
    EMAIL_DNS_TIMEOUT: float = 3.0
    EMAIL_DNS_CACHE_TTL: int = 3600
    # Si es True, un fallo transitorio de DNS permite crear/editar el usuario.
    # Por defecto es False (fail-closed): no se aceptan dominios dudosos.
    EMAIL_VERIFICACION_FAIL_OPEN: bool = False

    # envío de correos y recuperación de contraseña
    # "console" imprime el correo en el log (desarrollo/demo); "smtp" lo envía.
    EMAIL_BACKEND: Literal["console", "smtp"] = "console"
    FRONTEND_URL: str = "http://localhost:5173"
    EMAIL_FROM: str = "CESFAM PDC <no-reply@localhost>"
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_STARTTLS: bool = True
    PASSWORD_RESET_EXPIRE_MINUTES: int = 30
    PASSWORD_RESET_COOLDOWN_SECONDS: int = 60
    
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",  # Usa el operador / para unir rutas limpiamente
        extra="ignore"
    )

# Setting instance
settings = Settings()