from abc import ABC, abstractmethod
from typing import Optional
from app.models.appointment import Appointment


class BookingStrategy(ABC):
    """
    Define la interfaz para las estrategias de validacion de citas.
    
    Implementa el patron Strategy permitiendo definir una familia de algoritmos
    de validacion encapsulados e intercambiables. Elimina condicionales complejos
    y facilita agregar nuevas reglas sin modificar codigo existente.
    """

    @abstractmethod
    def validate(self, appointment: Appointment) -> tuple[bool, Optional[str]]:
        """
        Valida una cita segun las reglas especificas de la estrategia.
        
        Retorna una tupla donde el primer elemento indica si la validacion
        fue exitosa y el segundo elemento contiene un mensaje de error
        en caso de fallo.
        """
        pass


class StandardBookingStrategy(BookingStrategy):
    """
    Estrategia de validacion estandar para citas sin requisitos especiales.
    
    Aplicable a pacientes particulares sin seguro y consultas generales.
    Realiza validacion basica verificando solo la existencia del objeto.
    """

    def validate(self, appointment: Appointment) -> tuple[bool, Optional[str]]:
        """
        Valida que el objeto de cita no sea nulo.
        
        En un sistema real verificaria disponibilidad del medico,
        horarios laborales y conflictos de agenda.
        """
        if appointment is None:
            return False, "El objeto Appointment no puede ser None"

        return True, None


class InsuranceBookingStrategy(BookingStrategy):
    """
    Estrategia de validacion para citas con cobertura de seguro medico.
    
    Aplicable a pacientes con seguro medico y citas que requieren
    autorizacion previa. Valida la presencia y formato del identificador
    de aseguradora.
    """

    def validate(self, appointment: Appointment) -> tuple[bool, Optional[str]]:
        """
        Valida que exista un identificador de aseguradora valido.
        
        Verifica la presencia del campo insurance_id y su formato minimo.
        En un sistema real validaria contra el servicio de la aseguradora.
        """
        if appointment is None:
            return False, "El objeto Appointment no puede ser None"

        if not appointment.insurance_id or appointment.insurance_id.strip() == "":
            return False, (
                "Las citas con seguro médico requieren un ID de aseguradora válido. "
                "Proporcione el campo 'insurance_id'."
            )

        if len(appointment.insurance_id) < 5:
            return False, "El ID de aseguradora debe tener al menos 5 caracteres"

        return True, None


class PriorityBookingStrategy(BookingStrategy):
    """
    Estrategia de validacion para casos prioritarios o urgentes.
    
    Aplicable a pacientes con membresia premium y emergencias medicas.
    Aplica validacion laxa aprobando todas las citas con prioridad maxima.
    """

    def validate(self, appointment: Appointment) -> tuple[bool, Optional[str]]:
        """
        Valida citas prioritarias siempre como exitosas.
        
        En un sistema real notificaria al personal medico sobre
        la urgencia del caso.
        """
        return True, None


class BookingContext:
    """
    Contexto que mantiene y utiliza una estrategia de validacion.
    
    Mantiene una referencia a la estrategia actual, delega la validacion
    a dicha estrategia y permite cambiarla en tiempo de ejecucion.
    """

    def __init__(self, strategy: BookingStrategy):
        """Inicializa el contexto con la estrategia especificada."""
        self._strategy = strategy

    def set_strategy(self, strategy: BookingStrategy) -> None:
        """Establece una nueva estrategia de validacion."""
        self._strategy = strategy

    def execute_validation(
        self, appointment: Appointment
    ) -> tuple[bool, Optional[str]]:
        """
        Ejecuta la validacion delegando a la estrategia configurada.
        
        Retorna el resultado de la validacion como una tupla.
        """
        return self._strategy.validate(appointment)
