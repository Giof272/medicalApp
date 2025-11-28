from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from typing import Literal, Optional
from datetime import datetime
import logging

# Configuración de logging estructurado
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Inicialización de FastAPI
app = FastAPI(
    title="Notifications Service - Medical Appointment System",
    description="Servicio Mock de notificaciones implementando patrón Observer (Remote Observer)",
    version="1.0.0",
    docs_url="/docs",
)


class NotificationType(str):
    """
    Define los tipos de notificación soportados por el sistema.

    Esta enumeración establece los canales de comunicación disponibles
    para enviar notificaciones a los usuarios del sistema.
    """

    EMAIL = "EMAIL"
    SMS = "SMS"
    PUSH = "PUSH"


class NotificationRequest(BaseModel):
    """
    Representa el esquema de datos para las solicitudes de notificación.

    Este modelo define el contrato que los servicios externos deben cumplir
    cuando envían notificaciones a través del patrón Observer remoto.
    Valida el tipo de notificación, el destinatario y el contenido del mensaje.
    """

    type: Literal["EMAIL", "SMS", "PUSH"] = Field(
        ..., description="Tipo de notificación a enviar"
    )
    recipient: str = Field(
        ..., description="Destinatario (email, teléfono o device_id)"
    )
    subject: Optional[str] = Field(None, description="Asunto (solo para EMAIL)")
    message: str = Field(..., description="Contenido del mensaje")
    metadata: Optional[dict] = Field(
        default_factory=dict, description="Datos adicionales del evento"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "type": "EMAIL",
                "recipient": "patient123@example.com",
                "subject": "Confirmación de Cita Médica",
                "message": "Su cita con Dr. García ha sido confirmada para el 20/12/2024 a las 10:00",
                "metadata": {"appointment_id": 999, "patient_id": 101, "doctor_id": 5},
            }
        }


class NotificationResponse(BaseModel):
    """
    Representa el esquema de respuesta para notificaciones procesadas.

    Este modelo contiene información sobre el resultado del procesamiento
    de una notificación, incluyendo su identificador único, estado
    de éxito y marca temporal de procesamiento.
    """

    success: bool
    notification_id: str
    timestamp: datetime
    message: str


@app.post(
    "/notify",
    response_model=NotificationResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Enviar notificación (Mock)",
    description="Endpoint que simula el envío de notificaciones. Implementa el patrón Observer remoto.",
)
async def send_notification(request: NotificationRequest):
    """
    Procesa y envía notificaciones implementando el patrón Observer remoto.

    Este endpoint actúa como observador remoto, siendo invocado por el
    Scheduling Service cuando ocurren eventos relevantes en el sistema.
    En el modo actual (MOCK), simula el envío de notificaciones mediante
    logs estructurados.

    En un entorno de producción, este endpoint se integraría con:
    - Proveedores de email (SendGrid, AWS SES, Mailgun)
    - Servicios SMS (Twilio, Amazon SNS, Nexmo)
    - Plataformas de notificaciones push (Firebase Cloud Messaging, OneSignal)

    Args:
        request: Objeto NotificationRequest con los datos de la notificación
                 (tipo, destinatario, mensaje y metadatos)

    Returns:
        NotificationResponse: Objeto con el resultado del procesamiento,
                            incluyendo ID de notificación y timestamp

    Raises:
        HTTPException: Si ocurre un error durante el procesamiento
                      (código 500 - INTERNAL_SERVER_ERROR)
    """
    try:
        # Generar ID único para la notificación
        notification_id = f"NOTIF-{datetime.now().strftime('%Y%m%d%H%M%S')}-{hash(request.recipient) % 10000}"

        # Simular envío según el tipo de notificación
        if request.type == "EMAIL":
            logger.info(
                f"[EMAIL MOCK] Procesando envío de correo electrónico\n"
                f"   Para: {request.recipient}\n"
                f"   Asunto: {request.subject or 'Sin asunto'}\n"
                f"   Mensaje: {request.message}\n"
                f"   ID Notificación: {notification_id}\n"
                f"   Metadata: {request.metadata}"
            )

        elif request.type == "SMS":
            logger.info(
                f"[SMS MOCK] Procesando envío de mensaje de texto\n"
                f"   Para: {request.recipient}\n"
                f"   Mensaje: {request.message}\n"
                f"   ID Notificación: {notification_id}\n"
                f"   Metadata: {request.metadata}"
            )

        elif request.type == "PUSH":
            logger.info(
                f"[PUSH MOCK] Procesando envío de notificación push\n"
                f"   Device ID: {request.recipient}\n"
                f"   Mensaje: {request.message}\n"
                f"   ID Notificación: {notification_id}\n"
                f"   Metadata: {request.metadata}"
            )

        return NotificationResponse(
            success=True,
            notification_id=notification_id,
            timestamp=datetime.now(),
            message=f"Notificación {request.type} procesada correctamente (MOCK)",
        )

    except Exception as e:
        logger.error(
            f"[ERROR] Fallo en el procesamiento de notificación: {str(e)}",
            exc_info=True,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al procesar notificación: {str(e)}",
        )


@app.get("/health", summary="Health check del servicio", status_code=status.HTTP_200_OK)
async def health_check():
    """
    Verifica el estado operativo del servicio de notificaciones.

    Este endpoint permite a los sistemas de monitoreo y orquestación
    comprobar que el servicio está activo y respondiendo correctamente.

    Returns:
        dict: Información sobre el estado del servicio, patrón implementado
              y modo de operación actual
    """
    return {
        "status": "healthy",
        "service": "notifications",
        "timestamp": datetime.now().isoformat(),
        "pattern": "Observer (Remote Observer)",
        "mode": "MOCK - No real notifications",
    }


@app.on_event("startup")
async def startup_event():
    """
    Ejecuta las operaciones de inicialización del servicio.

    Este método se invoca automáticamente al iniciar la aplicación FastAPI,
    registrando información sobre el servicio y su configuración actual.
    """
    logger.info("Notifications Service iniciado (MOCK MODE)")
    logger.info("Patrón implementado: Observer - Remote Observer")
    logger.info("Modo simulación: Las notificaciones solo se registran en logs")


@app.on_event("shutdown")
async def shutdown_event():
    """
    Ejecuta las operaciones de cierre del servicio.

    Este método se invoca automáticamente al detener la aplicación FastAPI,
    permitiendo realizar tareas de limpieza y registro de cierre del servicio.
    """
    logger.info("Notifications Service detenido")


@app.get("/")
async def root():
    """
    Proporciona información básica sobre el servicio de notificaciones.

    Este endpoint raíz devuelve metadatos del servicio, incluyendo
    su estado operativo, patrones implementados y tipos de notificación
    soportados. Útil para descubrimiento y validación de la API.

    Returns:
        dict: Información general del servicio y enlace a documentación
    """
    return {
        "service": "Notifications Service",
        "status": "operational",
        "mode": "MOCK",
        "patterns": ["Observer"],
        "supported_types": ["EMAIL", "SMS", "PUSH"],
        "documentation": "/docs",
    }
