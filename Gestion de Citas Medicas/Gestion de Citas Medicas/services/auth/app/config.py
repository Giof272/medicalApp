import os
from dotenv import load_dotenv

# Carga variables de entorno desde archivo .env si existe
load_dotenv()


class Settings:
    """
    Proporciona configuración centralizada para el servicio de autenticación.
    
    Esta clase gestiona todas las variables de entorno y configuraciones
    necesarias para el correcto funcionamiento del servicio de identidad,
    incluyendo conexión a PostgreSQL, configuración JWT y parámetros de seguridad.
    """
    
    # Configuración de Base de Datos
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql://auth_user:auth_password@auth_db:5432/auth_db"
    )
    
    # Configuración JWT
    SECRET_KEY: str = os.getenv(
        "SECRET_KEY",
        "your-secret-key-change-this-in-production-use-openssl-rand-hex-32"
    )
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
    
    # Configuración del Servicio
    SERVICE_NAME: str = "Auth Service"
    SERVICE_PORT: int = 4001
    
    # Configuración de Seguridad
    BCRYPT_ROUNDS: int = 12  # Número de rondas para bcrypt (mayor = más seguro pero más lento)


# Instancia global de configuración
settings = Settings()
