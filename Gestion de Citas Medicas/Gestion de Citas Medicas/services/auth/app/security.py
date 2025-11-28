from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from jose import JWTError, jwt
from passlib.context import CryptContext
from .config import settings

# Contexto de Passlib para hashing de contraseñas con bcrypt
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """
    Genera un hash bcrypt de una contraseña en texto plano.

    Esta función utiliza bcrypt con el número de rondas configurado
    para crear un hash seguro de la contraseña. El resultado incluye
    el salt automáticamente, permitiendo verificación posterior.
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verifica si una contraseña en texto plano coincide con su hash.

    Esta función compara una contraseña proporcionada por el usuario
    con el hash almacenado en la base de datos, utilizando bcrypt
    para realizar la verificación de forma segura.
    """
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(
    data: Dict[str, Any], expires_delta: Optional[timedelta] = None
) -> str:
    """
    Crea un token JWT firmado con los datos proporcionados.

    Esta función genera un JSON Web Token (JWT) firmado con HS256,
    incluyendo un tiempo de expiración. El token contiene información
    del usuario (claims) y puede ser verificado posteriormente.
    """
    to_encode = data.copy()

    # Calcula el tiempo de expiración
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )

    # Añade el claim de expiración
    to_encode.update({"exp": expire})

    # Genera y firma el token JWT
    encoded_jwt = jwt.encode(
        to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM
    )
    return encoded_jwt


def decode_access_token(token: str) -> Optional[Dict[str, Any]]:
    """
    Decodifica y verifica un token JWT.

    Esta función valida la firma del token, verifica que no haya expirado
    y extrae los claims contenidos. Si el token es inválido o ha expirado,
    retorna None.
    """
    try:
        # Decodifica y verifica el token
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
        return payload
    except JWTError:
        # Token inválido, expirado o firma incorrecta
        return None
