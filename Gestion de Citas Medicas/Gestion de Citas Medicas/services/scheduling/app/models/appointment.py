from datetime import datetime
from typing import Optional
from enum import Enum


class AppointmentStatus(str, Enum):
    """Define los estados posibles de una cita medica."""
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    CANCELLED = "CANCELLED"
    COMPLETED = "COMPLETED"


class Appointment:
    """
    Representa una cita medica en el sistema.
    
    Entidad de dominio que encapsula la informacion de una cita entre
    un paciente y un medico. La construccion debe realizarse mediante
    el AppointmentBuilder para garantizar validaciones.
    """
    
    def __init__(
        self,
        patient_id: int,
        doctor_id: int,
        start_time: datetime,
        end_time: datetime,
        status: AppointmentStatus = AppointmentStatus.PENDING,
        notes: Optional[str] = None,
        insurance_id: Optional[str] = None,
        appointment_id: Optional[int] = None
    ):
        self.id = appointment_id
        self.patient_id = patient_id
        self.doctor_id = doctor_id
        self.start_time = start_time
        self.end_time = end_time
        self.status = status
        self.notes = notes
        self.insurance_id = insurance_id
        self.created_at = datetime.now()
    
    def to_dict(self) -> dict:
        """Serializa el objeto a un diccionario para respuestas API."""
        return {
            "id": self.id,
            "patient_id": self.patient_id,
            "doctor_id": self.doctor_id,
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat(),
            "status": self.status.value,
            "notes": self.notes,
            "insurance_id": self.insurance_id,
            "created_at": self.created_at.isoformat()
        }
    
    def __repr__(self) -> str:
        return f"<Appointment(id={self.id}, patient={self.patient_id}, doctor={self.doctor_id}, time={self.start_time})>"