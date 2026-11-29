"""Envío de correos transaccionales.

Backends disponibles:
- ``console``: imprime el correo en el log (desarrollo y demos sin red).
- ``smtp``: envía por SMTP, por ejemplo Gmail con contraseña de aplicación.

La lógica de negocio no depende del proveedor: para cambiar de servicio basta
con ajustar ``EMAIL_BACKEND`` y las variables ``SMTP_*``.
"""

import html
from email.message import EmailMessage
from urllib.parse import quote

from backend.core.config import settings


def construir_enlace_reset(token: str) -> str:
    base = settings.FRONTEND_URL.rstrip("/")
    return f"{base}/restablecer?token={quote(token)}"


def _cuerpo_texto(nombre: str, enlace: str) -> str:
    minutos = settings.PASSWORD_RESET_EXPIRE_MINUTES
    return (
        f"Hola {nombre},\n\n"
        "Recibimos una solicitud para restablecer la contraseña de tu "
        "cuenta en el sistema OIRS del CESFAM Padre Las Casas.\n\n"
        f"Abre este enlace para crear una nueva contraseña:\n{enlace}\n\n"
        f"El enlace vence en {minutos} minutos y solo puede usarse una vez.\n"
        "Si no solicitaste este cambio, puedes ignorar este mensaje.\n"
    )


def _cuerpo_html(nombre: str, enlace: str) -> str:
    minutos = settings.PASSWORD_RESET_EXPIRE_MINUTES
    nombre_seguro = html.escape(nombre)
    enlace_seguro = html.escape(enlace, quote=True)
    return f"""\
<!doctype html>
<html lang="es">
  <body style="font-family: Arial, sans-serif; color: #0f172a;">
    <p>Hola {nombre_seguro},</p>
    <p>
      Recibimos una solicitud para restablecer la contraseña de tu cuenta en
      el sistema OIRS del CESFAM Padre Las Casas.
    </p>
    <p>
      <a href="{enlace_seguro}"
         style="display:inline-block;padding:10px 16px;border-radius:8px;
                background:#0f766e;color:#ffffff;text-decoration:none;">
        Crear nueva contraseña
      </a>
    </p>
    <p>El enlace vence en {minutos} minutos y solo puede usarse una vez.</p>
    <p>Si no solicitaste este cambio, puedes ignorar este mensaje.</p>
  </body>
</html>
"""


async def enviar_correo_recuperacion(
    destinatario: str,
    nombre: str,
    token: str,
) -> None:
    """Envía (o imprime) el enlace de recuperación de contraseña."""
    enlace = construir_enlace_reset(token)
    asunto = "Recuperación de contraseña · CESFAM PDC"

    if settings.EMAIL_BACKEND == "console":
        # print (no logger) para que el enlace siempre quede visible en la
        # consola de desarrollo/demo, sin depender de la configuración de logs.
        print(
            "\n"
            "========== CORREO (modo consola) ==========\n"
            f"Para: {destinatario}\n"
            f"Asunto: {asunto}\n"
            f"Enlace de recuperación: {enlace}\n"
            "===========================================",
            flush=True,
        )
        return

    if settings.EMAIL_BACKEND != "smtp":
        raise RuntimeError(
            f"EMAIL_BACKEND desconocido: {settings.EMAIL_BACKEND!r}"
        )

    # Import perezoso: el modo consola no necesita la dependencia.
    import aiosmtplib

    message = EmailMessage()
    message["From"] = settings.EMAIL_FROM
    message["To"] = destinatario
    message["Subject"] = asunto
    message.set_content(_cuerpo_texto(nombre, enlace))
    message.add_alternative(_cuerpo_html(nombre, enlace), subtype="html")

    await aiosmtplib.send(
        message,
        hostname=settings.SMTP_HOST,
        port=settings.SMTP_PORT,
        username=settings.SMTP_USER or None,
        password=settings.SMTP_PASSWORD or None,
        start_tls=settings.SMTP_STARTTLS,
        timeout=15,
    )
