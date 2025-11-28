from sqlalchemy import Column, Integer, String, Enum as SQLEnum
from enum import Enum
from .database import Base


class UserRole(str, Enum):
    """
    Define los roles de usuario disponibles en el sistema.

    Esta enumeración establece los diferentes niveles de acceso
    y permisos que puede tener un usuario en la plataforma médica.
    """

    PATIENT = "PATIENT"  # Paciente que agenda citas
    DOCTOR = "DOCTOR"  # Médico que atiende citas
    ADMIN = "ADMIN"  # Administrador del sistema


class User(Base):
    """
    Representa un usuario registrado en el sistema de autenticación.

    Este modelo ORM almacena la información básica de identidad de los usuarios,
    incluyendo credenciales hasheadas y roles asignados. La contraseña nunca
    se almacena en texto plano, siempre se utiliza bcrypt para el hashing.
    """

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(SQLEnum(UserRole), nullable=False, default=UserRole.PATIENT)

    def __repr__(self):
        """
        Proporciona representación en string del usuario.
        """
        return f"<User(id={self.id}, email='{self.email}', role='{self.role}')>"
