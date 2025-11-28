"""
Configuración de la base de datos para el servicio de scheduling.

Este módulo configura SQLAlchemy para conectarse a PostgreSQL y
gestiona la creación de sesiones de base de datos.
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# URL de conexión a PostgreSQL desde variables de entorno
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://scheduling_user:scheduling_pass@scheduling_db:5432/scheduling_db",
)

# Configuración del engine de SQLAlchemy
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,  # Verifica la conexión antes de usar
    pool_size=10,
    max_overflow=20,
)

# Configuración de la sesión
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base para los modelos
Base = declarative_base()


def get_db():
    """
    Generador de sesiones de base de datos.

    Proporciona una sesión de base de datos que se cierra automáticamente
    después de su uso. Diseñado para ser usado como dependencia en FastAPI.

    Yields:
        Session: Sesión de base de datos SQLAlchemy
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    Inicializa las tablas de la base de datos.

    Crea todas las tablas definidas en los modelos SQLAlchemy
    si no existen en la base de datos.
    """
    Base.metadata.create_all(bind=engine)
