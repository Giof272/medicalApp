from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Optional
from .models import UserRole


class UserRegisterRequest(BaseModel):
    """
    Esquema para la solicitud de registro de nuevos usuarios.

    Valida los datos necesarios para crear una cuenta nueva,
    asegurando formato correcto del email y longitud mínima de contraseña.
    """

    email: EmailStr = Field(..., description="Correo electrónico del usuario")
    password: str = Field(
        ..., min_length=8, description="Contraseña (mínimo 8 caracteres)"
    )
    role: UserRole = Field(
        default=UserRole.PATIENT, description="Rol del usuario en el sistema"
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "email": "doctor.garcia@hospital.com",
                "password": "SecurePass123!",
                "role": "DOCTOR",
            }
        }
    )


class UserLoginRequest(BaseModel):
    """
    Esquema para la solicitud de inicio de sesión.

    Valida las credenciales proporcionadas por el usuario
    para autenticación en el sistema.
    """

    email: EmailStr = Field(..., description="Correo electrónico del usuario")
    password: str = Field(..., description="Contraseña del usuario")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {"email": "patient@example.com", "password": "MyPassword123"}
        }
    )


class TokenResponse(BaseModel):
    """
    Esquema de respuesta para tokens JWT generados.

    Proporciona el formato estándar OAuth2 para la respuesta
    de autenticación exitosa.
    """

    access_token: str = Field(..., description="Token JWT para autenticación")
    token_type: str = Field(default="bearer", description="Tipo de token OAuth2")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "token_type": "bearer",
            }
        }
    )


class UserResponse(BaseModel):
    """
    Esquema de respuesta con información básica del usuario.

    Proporciona datos públicos del usuario, excluyendo
    información sensible como el password hash.
    """

    id: int = Field(..., description="ID único del usuario")
    email: str = Field(..., description="Correo electrónico del usuario")
    role: UserRole = Field(..., description="Rol del usuario")

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 42,
                "email": "doctor.garcia@hospital.com",
                "role": "DOCTOR",
            }
        },
    )


class TokenVerifyRequest(BaseModel):
    """
    Esquema para verificación de tokens JWT.

    Utilizado por servicios internos para validar la autenticidad
    de tokens antes de procesar requests protegidos.
    """

    token: str = Field(..., description="Token JWT a verificar")


class TokenVerifyResponse(BaseModel):
    """
    Esquema de respuesta para verificación de tokens.

    Indica si un token es válido y proporciona información
    del usuario asociado si la verificación es exitosa.
    """

    valid: bool = Field(..., description="Indica si el token es válido")
    user_id: Optional[int] = Field(None, description="ID del usuario")
    email: Optional[str] = Field(None, description="Email del usuario")
    role: Optional[str] = Field(None, description="Rol del usuario")
