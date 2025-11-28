from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.orm import Session
from app.models.schemas import AppointmentRequest, AppointmentResponse, BookingType
from app.models.db_models import AppointmentDB
from app.database import get_db
from app.patterns.builder import AppointmentBuilder
from app.patterns.strategy import (
    BookingContext,
    StandardBookingStrategy,
    InsuranceBookingStrategy,
    PriorityBookingStrategy,
)
from app.patterns.observer import get_event_manager
from datetime import datetime
import logging
import httpx
import os

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/appointments", tags=["Appointments"])

# Configuración de URLs de servicios externos
NOTIFICATION_SERVICE_URL = os.getenv(
    "NOTIFICATION_SERVICE_URL", "http://notifications_service:4003"
)


def get_strategy_for_booking_type(booking_type: BookingType):
    """
    Retorna la estrategia de validacion correspondiente al tipo de reserva.

    Implementa un factory method que mapea tipos de reserva a estrategias.
    """
    strategies = {
        BookingType.STANDARD: StandardBookingStrategy(),
        BookingType.INSURANCE: InsuranceBookingStrategy(),
        BookingType.PRIORITY: PriorityBookingStrategy(),
    }
    return strategies.get(booking_type, StandardBookingStrategy())


async def send_notification_callback(event_data: dict) -> None:
    """
    Callback observador que envia notificaciones al servicio remoto.

    Invocado automaticamente por el EventManager cuando ocurre un evento
    de creacion de cita. Implementa comunicacion asincrona HTTP con el
    servicio de notificaciones siguiendo el patron Observer distribuido.
    """
    try:
        logger.info(
            f"Observer activado: Enviando notificacion para evento '{event_data.get('event_type')}'"
        )

        # Construir payload para el servicio de notificaciones
        notification_payload = {
            "type": "EMAIL",
            "recipient": f"patient{event_data.get('patient_id')}@example.com",
            "subject": "Confirmación de Cita Médica",
            "message": (
                f"Su cita ha sido confirmada.\n"
                f"Doctor ID: {event_data.get('doctor_id')}\n"
                f"Fecha: {event_data.get('start_time')}\n"
                f"ID de Cita: {event_data.get('appointment_id')}"
            ),
            "metadata": {
                "appointment_id": event_data.get("appointment_id"),
                "patient_id": event_data.get("patient_id"),
                "doctor_id": event_data.get("doctor_id"),
                "source_event": event_data.get("event_type"),
            },
        }

        # Enviar notificación de forma asíncrona
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.post(
                f"{NOTIFICATION_SERVICE_URL}/notify", json=notification_payload
            )

            if response.status_code == 202:
                logger.info(
                    f"Notificacion enviada exitosamente. "
                    f"Response: {response.json()}"
                )
            else:
                logger.warning(
                    f"Servicio de notificaciones respondio con status {response.status_code}"
                )

    except httpx.TimeoutException:
        logger.error("Timeout al intentar conectar con servicio de notificaciones")

    except httpx.RequestError as e:
        logger.error(f"Error de conexion con servicio de notificaciones: {str(e)}")

    except Exception as e:
        logger.error(
            f"Error inesperado en callback de notificacion: {str(e)}", exc_info=True
        )


# Inicializar EventManager y registrar callbacks
event_manager = get_event_manager()
event_manager.subscribe("APPOINTMENT_CREATED", send_notification_callback)
logger.info("Callback de notificaciones registrado en EventManager")


@router.post(
    "/",
    response_model=AppointmentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear nueva cita medica",
    description="Crea una cita aplicando patrones Builder y Strategy para construccion y validacion",
)
async def create_appointment(request: AppointmentRequest):
    """
    Crea una nueva cita medica aplicando patrones de diseno.

    Flujo de ejecucion:
    1. Validacion de entrada con Pydantic
    2. Construccion del objeto con Builder Pattern
    3. Validacion de reglas de negocio con Strategy Pattern
    4. Persistencia simulada
    5. Notificacion a observers con Observer Pattern
    6. Retorno de respuesta al cliente
    """
    try:
        # Construccion del objeto usando Builder Pattern
        logger.info(
            f"Construyendo cita para paciente {request.patient_id} con doctor {request.doctor_id}"
        )

        builder = AppointmentBuilder()
        appointment = (
            builder.set_patient(request.patient_id)
            .set_doctor(request.doctor_id)
            .set_time_slot(request.start_time, request.end_time)
            .set_notes(request.notes)
            .set_insurance(request.insurance_id)
            .build()
        )

        logger.info(f"Cita construida exitosamente: {appointment}")

    except ValueError as e:
        logger.warning(f"Error en construcción de cita: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "error": "Validation Error",
                "message": str(e),
                "pattern": "Builder Pattern Validation",
            },
        )

    # Validacion de reglas de negocio usando Strategy Pattern
    try:
        strategy = get_strategy_for_booking_type(request.booking_type)
        context = BookingContext(strategy)

        is_valid, error_message = context.execute_validation(appointment)

        if not is_valid:
            logger.warning(f"Validacion estrategica fallo: {error_message}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "error": "Business Rule Violation",
                    "message": error_message,
                    "pattern": "Strategy Pattern Validation",
                    "strategy_used": strategy.__class__.__name__,
                },
            )

        logger.info(
            f"Validacion estrategica exitosa usando {strategy.__class__.__name__}"
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error inesperado en validación: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error interno en validación de cita",
        )

    # Persistir en la base de datos
    db: Session = next(get_db())
    try:
        db_appointment = AppointmentDB(
            patient_id=appointment.patient_id,
            doctor_id=appointment.doctor_id,
            start_time=appointment.start_time,
            end_time=appointment.end_time,
            status=appointment.status,
            booking_type=request.booking_type.value,
            notes=appointment.notes,
            insurance_id=appointment.insurance_id,
        )
        db.add(db_appointment)
        db.commit()
        db.refresh(db_appointment)

        logger.info(f"Cita creada exitosamente con ID {db_appointment.id}")

        # Notificar a observers usando Observer Pattern
        try:
            await event_manager.notify(
                event_type="APPOINTMENT_CREATED",
                data={
                    "appointment_id": db_appointment.id,
                    "patient_id": db_appointment.patient_id,
                    "doctor_id": db_appointment.doctor_id,
                    "start_time": db_appointment.start_time.isoformat(),
                    "end_time": db_appointment.end_time.isoformat(),
                    "status": db_appointment.status.value,
                    "notes": db_appointment.notes,
                    "insurance_id": db_appointment.insurance_id,
                },
            )
            logger.info("Evento APPOINTMENT_CREATED notificado a observers")

        except Exception as e:
            logger.error(f"Error al notificar observers: {str(e)}", exc_info=True)

        # Retornar respuesta al cliente
        return AppointmentResponse(**db_appointment.to_dict())

    except Exception as e:
        db.rollback()
        logger.error(f"Error al guardar cita en base de datos: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al crear la cita en la base de datos",
        )
    finally:
        db.close()


@router.get("", summary="Listar todas las citas", status_code=status.HTTP_200_OK)
async def list_appointments(db: Session = Depends(get_db)):
    """
    Retorna la lista de todas las citas agendadas en el sistema.
    Consulta directamente la base de datos.
    """
    try:
        appointments = (
            db.query(AppointmentDB).order_by(AppointmentDB.start_time.desc()).all()
        )
        appointments_dict = [appt.to_dict() for appt in appointments]

        return {"appointments": appointments_dict, "total": len(appointments_dict)}

    except Exception as e:
        logger.error(f"Error al listar citas: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al obtener las citas",
        )


@router.get(
    "/patient/{patient_id}",
    summary="Listar citas de un paciente",
    status_code=status.HTTP_200_OK,
)
async def list_patient_appointments(patient_id: int, db: Session = Depends(get_db)):
    """
    Retorna todas las citas de un paciente especifico.
    Filtra las citas por el ID del paciente proporcionado.
    """
    try:
        appointments = (
            db.query(AppointmentDB)
            .filter(AppointmentDB.patient_id == patient_id)
            .order_by(AppointmentDB.start_time.desc())
            .all()
        )

        appointments_dict = [appt.to_dict() for appt in appointments]

        return {
            "patient_id": patient_id,
            "appointments": appointments_dict,
            "total": len(appointments_dict),
        }

    except Exception as e:
        logger.error(f"Error al listar citas del paciente {patient_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al obtener las citas del paciente",
        )


@router.get(
    "/doctor/{doctor_id}",
    summary="Listar citas de un doctor",
    status_code=status.HTTP_200_OK,
)
async def list_doctor_appointments(doctor_id: int, db: Session = Depends(get_db)):
    """
    Retorna todas las citas de un doctor especifico.
    Filtra las citas por el ID del doctor proporcionado.
    """
    try:
        appointments = (
            db.query(AppointmentDB)
            .filter(AppointmentDB.doctor_id == doctor_id)
            .order_by(AppointmentDB.start_time.desc())
            .all()
        )

        appointments_dict = [appt.to_dict() for appt in appointments]

        return {
            "doctor_id": doctor_id,
            "appointments": appointments_dict,
            "total": len(appointments_dict),
        }

    except Exception as e:
        logger.error(f"Error al listar citas del doctor {doctor_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al obtener las citas del doctor",
        )


@router.patch(
    "/{appointment_id}/status",
    summary="Actualizar estado de una cita",
    status_code=status.HTTP_200_OK,
)
async def update_appointment_status(
    appointment_id: int, new_status: str, db: Session = Depends(get_db)
):
    """
    Actualiza el estado de una cita existente.
    Usado principalmente por doctores para cambiar el estado de PENDING a CONFIRMED, COMPLETED o CANCELLED.
    """
    try:
        appointment = (
            db.query(AppointmentDB).filter(AppointmentDB.id == appointment_id).first()
        )

        if not appointment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Cita con ID {appointment_id} no encontrada",
            )

        # Validar que el nuevo estado sea válido
        from app.models.appointment import AppointmentStatus

        try:
            status_enum = AppointmentStatus(new_status)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Estado inválido: {new_status}. Valores permitidos: PENDING, CONFIRMED, COMPLETED, CANCELLED",
            )

        appointment.status = status_enum
        db.commit()
        db.refresh(appointment)

        logger.info(f"Estado de cita {appointment_id} actualizado a {new_status}")

        return {
            "message": "Estado actualizado exitosamente",
            "appointment": appointment.to_dict(),
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Error al actualizar estado de cita {appointment_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al actualizar el estado de la cita",
        )


@router.patch(
    "/{appointment_id}/observations",
    summary="Agregar observaciones a una cita",
    status_code=status.HTTP_200_OK,
)
async def update_appointment_observations(
    appointment_id: int, observations: str, db: Session = Depends(get_db)
):
    """
    Agrega o actualiza las observaciones de una cita.
    Usado por doctores para agregar notas médicas después de la consulta.
    """
    try:
        appointment = (
            db.query(AppointmentDB).filter(AppointmentDB.id == appointment_id).first()
        )

        if not appointment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Cita con ID {appointment_id} no encontrada",
            )

        appointment.observations = observations
        db.commit()
        db.refresh(appointment)

        logger.info(f"Observaciones agregadas a cita {appointment_id}")

        return {
            "message": "Observaciones actualizadas exitosamente",
            "appointment": appointment.to_dict(),
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(
            f"Error al actualizar observaciones de cita {appointment_id}: {str(e)}"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al actualizar las observaciones de la cita",
        )


@router.get(
    "/health", summary="Health check del servicio", status_code=status.HTTP_200_OK
)
async def health_check():
    """Verifica que el servicio este operativo y retorna informacion de estado."""
    return {
        "status": "healthy",
        "service": "scheduling",
        "timestamp": datetime.now().isoformat(),
        "patterns_implemented": ["Builder", "Strategy", "Observer"],
        "observers_registered": len(
            event_manager._subscribers.get("APPOINTMENT_CREATED", [])
        ),
    }
