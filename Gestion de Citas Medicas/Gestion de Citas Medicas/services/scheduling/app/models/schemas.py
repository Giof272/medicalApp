from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from typing import Optional
from enum import Enum


class BookingType(str, Enum):
    """Define los tipos de reserva que determinan la estrategia de validacion."""

    STANDARD = "STANDARD"
    INSURANCE = "INSURANCE"
    PRIORITY = "PRIORITY"


class AppointmentRequest(BaseModel):
    """
    Schema de validacion para solicitudes de creacion de citas.
    
    Utiliza Pydantic para validar tipos de datos, campos obligatorios
    y formatos de fecha automaticamente.
    """

    patient_id: int = Field(..., gt=0, description="ID del paciente")
    doctor_id: int = Field(..., gt=0, description="ID del médico")
    start_time: datetime = Field(..., description="Fecha y hora de inicio (ISO 8601)")
    end_time: datetime = Field(..., description="Fecha y hora de fin (ISO 8601)")
    booking_type: BookingType = Field(
        default=BookingType.STANDARD,
        description="Tipo de booking que determina las reglas de validación",
    )
    notes: Optional[str] = Field(None, max_length=500, description="Notas adicionales")
    insurance_id: Optional[str] = Field(
        None,
        min_length=5,
        description="ID de aseguradora (requerido si booking_type=INSURANCE)",
    )

    @field_validator("end_time")
    @classmethod
    def validate_time_range(cls, v: datetime, info) -> datetime:
        """Valida que la hora de fin sea posterior a la hora de inicio."""
        if "start_time" in info.data and v <= info.data["start_time"]:
            raise ValueError("end_time debe ser posterior a start_time")
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "patient_id": 101,
                "doctor_id": 5,
                "start_time": "2024-12-20T10:00:00",
                "end_time": "2024-12-20T11:00:00",
                "booking_type": "INSURANCE",
                "notes": "Primera consulta - Dolor de cabeza",
                "insurance_id": "INS-12345",
            }
        }


class AppointmentResponse(BaseModel):
    """Schema de validacion para respuestas de citas creadas."""

    id: Optional[int]
    patient_id: int
    doctor_id: int
    start_time: datetime
    end_time: datetime
    status: str
    notes: Optional[str]
    insurance_id: Optional[str]
    created_at: datetime
