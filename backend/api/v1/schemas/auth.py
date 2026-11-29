from pydantic import Field, field_validator
from pydantic_core import PydanticCustomError

from backend.api.v1.schemas.common import ORMModel
from backend.api.v1.schemas.usuario import (
    EmailEntrada,
    validar_fortaleza_password,
)


class PasswordForgotRequest(ORMModel):
    email: EmailEntrada


class PasswordResetRequest(ORMModel):
    token: str = Field(min_length=20, max_length=200)
    password: str = Field(max_length=128)

    @field_validator("password")
    @classmethod
    def validar_password(cls, value: str) -> str:
        if len(value) < 8:
            raise PydanticCustomError(
                "password_corta",
                "La contraseña debe tener al menos 8 caracteres.",
            )
        return validar_fortaleza_password(value)
