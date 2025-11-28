from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from .config import settings

# Motor de SQLAlchemy conectado a PostgreSQL
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,  # Verifica la conexión antes de usarla
    echo=False,  # Cambia a True para ver las consultas SQL en logs
)

# Fábrica de sesiones de base de datos
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Clase base para los modelos ORM
Base = declarative_base()


def get_db():
    """
    Proporciona una sesión de base de datos para dependency injection.

    Esta función generadora crea una nueva sesión de SQLAlchemy para cada
    petición HTTP, asegurando el cierre adecuado de la conexión al finalizar.
    Se utiliza como dependencia en los endpoints de FastAPI.
    """
    
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    Inicializa la base de datos creando todas las tablas definidas.

    Esta función debe ser llamada al iniciar la aplicación para asegurar
    que todas las tablas necesarias existan en la base de datos. Utiliza
    los metadatos de SQLAlchemy para crear las tablas basadas en los modelos ORM.

    Note:
        Esta función no elimina datos existentes, solo crea tablas faltantes.
        Para un reset completo, se debe usar Base.metadata.drop_all() primero.
    """
    Base.metadata.create_all(bind=engine)
