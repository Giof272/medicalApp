"""
Modelos de base de datos SQLAlchemy para el servicio de scheduling.

Este módulo define las tablas de la base de datos usando SQLAlchemy ORM.
"""

from sqlalchemy import Column, Integer, String, DateTime, Enum as SQLEnum, Text
from sqlalchemy.sql import func
from datetime import datetime
from app.database import Base
from app.models.appointment import AppointmentStatus


class AppointmentDB(Base):
    """
    Modelo de tabla para citas médicas.

    Esta tabla almacena todas las citas del sistema con sus estados,
    observaciones y relaciones con pacientes y doctores.
    """

    __tablename__ = "appointments"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    patient_id = Column(Integer, nullable=False, index=True)
    doctor_id = Column(Integer, nullable=False, index=True)
    start_time = Column(DateTime, nullable=False, index=True)
    end_time = Column(DateTime, nullable=False)
    status = Column(
        SQLEnum(AppointmentStatus),
        default=AppointmentStatus.PENDING,
        nullable=False,
        index=True,
    )
    booking_type = Column(String(50), nullable=False)
    notes = Column(Text, nullable=True)
    observations = Column(
        Text, nullable=True
    )  # Para que el doctor agregue observaciones
    insurance_id = Column(String(100), nullable=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )

    def to_dict(self):
        """Convierte el modelo de base de datos a diccionario."""
        return {
            "id": self.id,
            "patient_id": self.patient_id,
            "doctor_id": self.doctor_id,
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "status": (
                self.status.value
                if isinstance(self.status, AppointmentStatus)
                else self.status
            ),
            "booking_type": self.booking_type,
            "notes": self.notes,
            "observations": self.observations,
            "insurance_id": self.insurance_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
