from datetime import datetime
from typing import Optional
from app.models.appointment import Appointment, AppointmentStatus


class AppointmentBuilder:
    """
    Implementa el patron Builder para la construccion de objetos Appointment.
    
    Separa la construccion de un objeto complejo de su representacion permitiendo
    que el mismo proceso de construccion pueda crear diferentes representaciones.
    Evita constructores con multiples parametros y permite validacion incremental.
    """

    def __init__(self):
        """Inicializa el builder con valores por defecto."""
        self._patient_id: Optional[int] = None
        self._doctor_id: Optional[int] = None
        self._start_time: Optional[datetime] = None
        self._end_time: Optional[datetime] = None
        self._status: AppointmentStatus = AppointmentStatus.PENDING
        self._notes: Optional[str] = None
        self._insurance_id: Optional[str] = None
        self._appointment_id: Optional[int] = None

    def set_patient(self, patient_id: int) -> "AppointmentBuilder":
        """
        Establece el identificador del paciente.
        
        Retorna la instancia actual para permitir method chaining.
        """
        self._patient_id = patient_id
        return self

    def set_doctor(self, doctor_id: int) -> "AppointmentBuilder":
        """
        Establece el identificador del medico.
        
        Retorna la instancia actual para permitir method chaining.
        """
        self._doctor_id = doctor_id
        return self

    def set_time_slot(
        self, start_time: datetime, end_time: datetime
    ) -> "AppointmentBuilder":
        """
        Establece el rango de tiempo de la cita.
        
        Retorna la instancia actual para permitir method chaining.
        """
        self._start_time = start_time
        self._end_time = end_time
        return self

    def set_status(self, status: AppointmentStatus) -> "AppointmentBuilder":
        """Establece el estado de la cita."""
        self._status = status
        return self

    def set_notes(self, notes: str) -> "AppointmentBuilder":
        """Establece notas adicionales opcionales."""
        self._notes = notes
        return self

    def set_insurance(self, insurance_id: str) -> "AppointmentBuilder":
        """Establece el identificador de la aseguradora."""
        self._insurance_id = insurance_id
        return self

    def set_id(self, appointment_id: int) -> "AppointmentBuilder":
        """Establece el identificador de la cita."""
        self._appointment_id = appointment_id
        return self

    def build(self) -> Appointment:
        """
        Construye y valida el objeto Appointment.
        
        Realiza las siguientes validaciones:
        - Verifica que los campos obligatorios esten presentes
        - Valida que la fecha no sea anterior al dia actual
        - Verifica coherencia temporal entre fechas de inicio y fin
        
        Retorna el objeto Appointment completamente construido.
        Lanza ValueError si alguna validacion falla.
        """
        # Validacion de campos obligatorios
        if self._patient_id is None:
            raise ValueError("El ID del paciente es obligatorio")

        if self._doctor_id is None:
            raise ValueError("El ID del doctor es obligatorio")

        if self._start_time is None or self._end_time is None:
            raise ValueError("Las fechas de inicio y fin son obligatorias")

        # Validacion de regla de negocio: no permitir citas en fechas pasadas
        now = datetime.now()
        start_date = self._start_time.date()
        current_date = now.date()

        if start_date < current_date:
            raise ValueError(
                f"No se pueden crear citas en fechas pasadas. "
                f"Fecha solicitada: {self._start_time.date()}, "
                f"Fecha actual: {now.date()}"
            )

        # Validacion de coherencia temporal
        if self._end_time <= self._start_time:
            raise ValueError(
                f"La fecha de fin debe ser posterior a la de inicio. "
                f"Inicio: {self._start_time.isoformat()}, "
                f"Fin: {self._end_time.isoformat()}"
            )

        # Construccion del objeto final
        return Appointment(
            patient_id=self._patient_id,
            doctor_id=self._doctor_id,
            start_time=self._start_time,
            end_time=self._end_time,
            status=self._status,
            notes=self._notes,
            insurance_id=self._insurance_id,
            appointment_id=self._appointment_id,
        )

    def reset(self) -> "AppointmentBuilder":
        """
        Reinicia el builder a su estado inicial.
        
        Permite reutilizar la misma instancia para construir multiples objetos.
        """
        self.__init__()
        return self
