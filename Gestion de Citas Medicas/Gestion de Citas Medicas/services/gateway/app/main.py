from fastapi import FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import httpx
import logging
import os
from typing import Any, Dict
from datetime import datetime

# Configuración de logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - [%(levelname)s] - %(name)s - %(message)s"
)
logger = logging.getLogger(__name__)


# Configuración de variables de entorno
class GatewayConfig:
    """
    Proporciona configuración centralizada del API Gateway.

    Esta clase gestiona las variables de entorno necesarias para el funcionamiento
    del gateway, incluyendo URLs de microservicios, configuración de CORS y timeouts.
    En un entorno de producción, estas variables deberían cargarse desde servicios
    de configuración externos (Consul, etcd) o sistemas de gestión de secretos.
    """

    # URLs de microservicios internos
    AUTH_SERVICE_URL = os.getenv("AUTH_SERVICE_URL")
    SCHEDULING_SERVICE_URL = os.getenv("SCHEDULING_SERVICE_URL")
    NOTIFICATION_SERVICE_URL = os.getenv("NOTIFICATION_SERVICE_URL")

    # Configuración de CORS
    CORS_ORIGINS = os.getenv("CORS_ORIGIN", "http://localhost:3000").split(",")

    # Timeouts para llamadas HTTP
    REQUEST_TIMEOUT = float(os.getenv("REQUEST_TIMEOUT", "30.0"))

    # Puerto del Gateway
    PORT = int(os.getenv("PORT", "8080"))


config = GatewayConfig()

# Configuración de FastAPI
app = FastAPI(
    title="Medical Appointment System - API Gateway",
    description=(
        "API Gateway implementando el patrón Facade (GoF) para "
        "simplificar el acceso a microservicios distribuidos"
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Configuración de CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],  # GET, POST, PUT, DELETE, etc.
    allow_headers=["*"],  # Authorization, Content-Type, etc.
)

# Configuración de cliente HTTP reutilizable
# Singleton implícito: httpx.AsyncClient se reutiliza en toda la app
http_client = httpx.AsyncClient(
    timeout=httpx.Timeout(config.REQUEST_TIMEOUT),
    limits=httpx.Limits(max_keepalive_connections=20, max_connections=100),
    follow_redirects=True,  # Seguir redirects 307 automáticamente
)


# Funciones auxiliares
async def proxy_request(
    method: str,
    target_url: str,
    json_data: Dict[str, Any] = None,
    headers: Dict[str, str] = None,
) -> tuple[int, Dict[str, Any]]:
    """
    Reenvía peticiones HTTP a los microservicios internos.

    Esta función auxiliar del patrón Facade encapsula la complejidad de la
    comunicación con los microservicios backend, proporcionando un mecanismo
    uniforme para el manejo de peticiones, timeouts, errores de conexión y
    propagación de headers de autenticación.
    """
    try:
        logger.info(f"[FACADE] Reenviando petición {method} a {target_url}")

        # Realizar petición al microservicio
        response = await http_client.request(
            method=method, url=target_url, json=json_data, headers=headers
        )

        logger.info(
            f"[FACADE] Respuesta recibida de {target_url}: Status {response.status_code}"
        )

        # Intentar parsear respuesta JSON
        try:
            response_data = response.json()
        except Exception:
            response_data = {"detail": response.text}

        return response.status_code, response_data

    except httpx.TimeoutException:
        logger.error(f"[FACADE] Timeout al llamar a {target_url}")
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail={
                "error": "Gateway Timeout",
                "message": f"El servicio interno no respondió a tiempo",
                "target_service": target_url,
            },
        )

    except httpx.ConnectError as e:
        logger.error(f"[FACADE] Error de conexión a {target_url}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "error": "Service Unavailable",
                "message": f"No se pudo conectar al servicio interno",
                "target_service": target_url,
                "hint": "El microservicio podría estar detenido o inaccesible",
            },
        )

    except Exception as e:
        logger.error(f"[FACADE] Error inesperado: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "Internal Gateway Error",
                "message": "Error inesperado en el API Gateway",
            },
        )


# Endpoints


@app.get("/")
async def root():
    """
    Proporciona información general sobre el API Gateway.

    Este endpoint raíz expone metadatos del servicio incluyendo el patrón
    arquitectónico implementado, servicios upstream configurados y enlaces
    a la documentación de la API.
    """
    return {
        "service": "API Gateway",
        "pattern": "Facade (GoF Structural Pattern)",
        "status": "operational",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
        "upstream_services": {
            "auth": config.AUTH_SERVICE_URL,
            "scheduling": config.SCHEDULING_SERVICE_URL,
            "notifications": config.NOTIFICATION_SERVICE_URL,
        },
        "documentation": {"swagger": "/docs", "redoc": "/redoc"},
    }


@app.get("/health")
async def health_check():
    """
    Verifica el estado operativo del API Gateway.

    Este endpoint permite a los sistemas de monitoreo, balanceadores de carga
    y herramientas de orquestación comprobar que el gateway está activo y
    respondiendo correctamente. En un entorno de producción, debería incluir
    verificaciones de conectividad con los microservicios dependientes.
    """
    return {
        "status": "healthy",
        "service": "api_gateway",
        "timestamp": datetime.now().isoformat(),
        "pattern": "Facade",
        "uptime_seconds": "N/A",  # Implementar lógica de uptime si es necesario
    }


# Proxy Endpoints - Scheduling Service


@app.post(
    "/api/appointments",
    summary="Crear cita médica (Proxy a Scheduling Service)",
    description=(
        "Este endpoint implementa el patrón Facade, reenviando la petición "
        "al microservicio de agendamiento de forma transparente para el cliente."
    ),
    tags=["Appointments (Facade)"],
)
async def create_appointment_proxy(request: Request):
    """
    Crea una cita médica mediante proxy al servicio de agendamiento.

    Este endpoint implementa el patrón Facade proporcionando un punto de entrada
    unificado para la creación de citas. El gateway actúa como intermediario,
    ocultando al cliente la complejidad de la arquitectura de microservicios.
    """
    try:
        # Parsear el body del request
        body = await request.json()
        logger.info(f"[FACADE] Recibida solicitud de creación de cita: {body}")

        # Extraer headers importantes (ej. Authorization para JWT)
        headers = {"Content-Type": "application/json"}
        if "authorization" in request.headers:
            headers["Authorization"] = request.headers["authorization"]

        # Construir URL del microservicio destino (con barra final para evitar 307 redirect)
        target_url = f"{config.SCHEDULING_SERVICE_URL}/api/v1/appointments/"

        # Reenviar petición usando la función helper del Facade
        status_code, response_data = await proxy_request(
            method="POST", target_url=target_url, json_data=body, headers=headers
        )

        # Retornar respuesta al cliente
        return JSONResponse(status_code=status_code, content=response_data)

    except HTTPException:
        # Propagar HTTPExceptions ya manejadas
        raise

    except Exception as e:
        logger.error(f"[FACADE] Error procesando solicitud de cita: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "Gateway Error",
                "message": "Error al procesar la solicitud de cita",
            },
        )


@app.get(
    "/api/appointments/{appointment_id}",
    summary="Obtener cita por ID (Proxy)",
    tags=["Appointments (Facade)"],
)
async def get_appointment_proxy(appointment_id: int, request: Request):
    """
    Obtiene los detalles de una cita médica específica mediante proxy.

    Este endpoint del patrón Facade reenvía la consulta al microservicio
    de scheduling, proporcionando una interfaz simplificada para la
    recuperación de información de citas por su identificador.
    """
    try:
        headers = {}
        if "authorization" in request.headers:
            headers["Authorization"] = request.headers["authorization"]

        target_url = (
            f"{config.SCHEDULING_SERVICE_URL}/api/v1/appointments/{appointment_id}"
        )

        status_code, response_data = await proxy_request(
            method="GET", target_url=target_url, headers=headers
        )

        return JSONResponse(status_code=status_code, content=response_data)

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f"[FACADE] Error obteniendo cita: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al obtener la cita",
        )


# Proxy Endpoints - Authentication


@app.post(
    "/api/auth/register",
    summary="Registro de usuario (Proxy a Auth Service)",
    tags=["Authentication (Facade)"],
)
async def register_proxy(request: Request):
    """
    Registra un nuevo usuario mediante proxy al servicio de autenticación.

    Este endpoint del patrón Facade reenvía las solicitudes de registro
    al microservicio de autenticación, proporcionando una interfaz unificada
    para la creación de nuevas cuentas de usuario.

    Args:
        request: Request HTTP con datos de registro (email, password, role)

    Returns:
        JSONResponse: Información del usuario registrado

    Raises:
        HTTPException: Si ocurre un error durante el registro
    """
    try:
        body = await request.json()
        logger.info(f"[FACADE] Recibida solicitud de registro de usuario")

        target_url = f"{config.AUTH_SERVICE_URL}/register"

        status_code, response_data = await proxy_request(
            method="POST", target_url=target_url, json_data=body
        )

        return JSONResponse(status_code=status_code, content=response_data)

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f"[FACADE] Error en registro: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error en el proceso de registro",
        )


@app.post(
    "/api/auth/login",
    summary="Login (Proxy a Auth Service)",
    tags=["Authentication (Facade)"],
)
async def login_proxy(request: Request):
    """
    Procesa solicitudes de autenticación mediante proxy al servicio de auth.

    Este endpoint del patrón Facade reenvía las peticiones de login al
    microservicio de autenticación, retornando un token JWT si las
    credenciales son válidas.

    Args:
        request: Request HTTP con credenciales (email, password)

    Returns:
        JSONResponse: Token JWT de acceso

    Raises:
        HTTPException: Si las credenciales son inválidas o hay error en el servicio
    """
    try:
        body = await request.json()
        logger.info(f"[FACADE] Recibida solicitud de login")

        target_url = f"{config.AUTH_SERVICE_URL}/login"

        status_code, response_data = await proxy_request(
            method="POST", target_url=target_url, json_data=body
        )

        return JSONResponse(status_code=status_code, content=response_data)

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f"[FACADE] Error en login: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error en el proceso de autenticación",
        )


@app.post(
    "/api/auth/verify",
    summary="Verificar token JWT (Proxy a Auth Service)",
    tags=["Authentication (Facade)"],
)
async def verify_token_proxy(request: Request):
    """
    Verifica la validez de un token JWT mediante proxy al servicio de auth.

    Este endpoint es utilizado internamente por el gateway o por otros
    servicios para validar tokens JWT antes de procesar requests protegidos.

    Args:
        request: Request HTTP con token JWT a verificar

    Returns:
        JSONResponse: Resultado de la verificación y datos del usuario

    Raises:
        HTTPException: Si ocurre un error durante la verificación
    """
    try:
        body = await request.json()
        logger.info(f"[FACADE] Recibida solicitud de verificación de token")

        target_url = f"{config.AUTH_SERVICE_URL}/verify"

        status_code, response_data = await proxy_request(
            method="POST", target_url=target_url, json_data=body
        )

        return JSONResponse(status_code=status_code, content=response_data)

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f"[FACADE] Error en verificación: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error en el proceso de verificación",
        )


@app.get(
    "/api/auth/doctors",
    summary="Listar doctores (Proxy a Auth Service)",
    tags=["Authentication (Facade)"],
)
async def list_doctors_proxy():
    """
    Lista todos los usuarios con rol de doctor mediante proxy al servicio de auth.

    Este endpoint permite obtener la lista de doctores disponibles en el
    sistema para poder seleccionarlos al agendar citas.
    """
    try:
        logger.info(f"[FACADE] Recibida solicitud de lista de doctores")

        target_url = f"{config.AUTH_SERVICE_URL}/doctors"

        status_code, response_data = await proxy_request(
            method="GET", target_url=target_url
        )

        return JSONResponse(status_code=status_code, content=response_data)

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f"[FACADE] Error obteniendo doctores: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al obtener la lista de doctores",
        )


@app.get(
    "/api/appointments",
    summary="Listar todas las citas (Proxy a Scheduling Service)",
    tags=["Appointments (Facade)"],
)
async def list_appointments_proxy():
    """
    Lista todas las citas del sistema mediante proxy al servicio de scheduling.

    Este endpoint permite obtener todas las citas registradas para
    propósitos administrativos o de visualización.
    """
    try:
        logger.info(f"[FACADE] Recibida solicitud de lista de citas")

        target_url = f"{config.SCHEDULING_SERVICE_URL}/api/v1/appointments"

        status_code, response_data = await proxy_request(
            method="GET", target_url=target_url
        )

        return JSONResponse(status_code=status_code, content=response_data)

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f"[FACADE] Error obteniendo citas: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al obtener las citas",
        )


@app.get(
    "/api/appointments/patient/{patient_id}",
    summary="Listar citas de un paciente (Proxy a Scheduling Service)",
    tags=["Appointments (Facade)"],
)
async def list_patient_appointments_proxy(patient_id: int):
    """
    Lista todas las citas de un paciente específico mediante proxy al servicio de scheduling.

    Este endpoint permite a los pacientes ver sus propias citas y a los
    administradores consultar las citas de cualquier paciente.
    """
    try:
        logger.info(f"[FACADE] Recibida solicitud de citas del paciente {patient_id}")

        target_url = (
            f"{config.SCHEDULING_SERVICE_URL}/api/v1/appointments/patient/{patient_id}"
        )

        status_code, response_data = await proxy_request(
            method="GET", target_url=target_url
        )

        return JSONResponse(status_code=status_code, content=response_data)

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f"[FACADE] Error obteniendo citas del paciente: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al obtener las citas del paciente",
        )


@app.get(
    "/api/appointments/doctor/{doctor_id}",
    summary="Listar citas de un doctor (Proxy a Scheduling Service)",
    tags=["Appointments (Facade)"],
)
async def list_doctor_appointments_proxy(doctor_id: int):
    """
    Lista todas las citas de un doctor específico mediante proxy al servicio de scheduling.

    Este endpoint permite a los doctores ver sus citas asignadas.
    """
    try:
        logger.info(f"[FACADE] Recibida solicitud de citas del doctor {doctor_id}")

        target_url = (
            f"{config.SCHEDULING_SERVICE_URL}/api/v1/appointments/doctor/{doctor_id}"
        )

        status_code, response_data = await proxy_request(
            method="GET", target_url=target_url
        )

        return JSONResponse(status_code=status_code, content=response_data)

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f"[FACADE] Error obteniendo citas del doctor: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al obtener las citas del doctor",
        )


@app.patch(
    "/api/appointments/{appointment_id}/status",
    summary="Actualizar estado de una cita (Proxy a Scheduling Service)",
    tags=["Appointments (Facade)"],
)
async def update_appointment_status_proxy(appointment_id: int, request: Request):
    """
    Actualiza el estado de una cita específica mediante proxy al servicio de scheduling.

    Este endpoint permite a los doctores cambiar el estado de una cita.
    """
    try:
        logger.info(
            f"[FACADE] Recibida solicitud para actualizar estado de cita {appointment_id}"
        )

        body = await request.json()
        new_status = body.get("new_status")

        if not new_status:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El campo 'new_status' es requerido",
            )

        target_url = (
            f"{config.SCHEDULING_SERVICE_URL}/api/v1/appointments/{appointment_id}/status"
            f"?new_status={new_status}"
        )

        status_code, response_data = await proxy_request(
            method="PATCH", target_url=target_url
        )

        return JSONResponse(status_code=status_code, content=response_data)

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f"[FACADE] Error actualizando estado de cita: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al actualizar el estado de la cita",
        )


@app.patch(
    "/api/appointments/{appointment_id}/observations",
    summary="Agregar observaciones a una cita (Proxy a Scheduling Service)",
    tags=["Appointments (Facade)"],
)
async def update_appointment_observations_proxy(appointment_id: int, request: Request):
    """
    Agrega observaciones a una cita específica mediante proxy al servicio de scheduling.

    Este endpoint permite a los doctores agregar notas médicas a una cita.
    """
    try:
        logger.info(
            f"[FACADE] Recibida solicitud para agregar observaciones a cita {appointment_id}"
        )

        body = await request.json()
        observations = body.get("observations")

        if not observations:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El campo 'observations' es requerido",
            )

        target_url = (
            f"{config.SCHEDULING_SERVICE_URL}/api/v1/appointments/{appointment_id}/observations"
            f"?observations={observations}"
        )

        status_code, response_data = await proxy_request(
            method="PATCH", target_url=target_url
        )

        return JSONResponse(status_code=status_code, content=response_data)

    except HTTPException:
        raise

    except Exception as e:
        logger.error(f"[FACADE] Error agregando observaciones a cita: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al agregar observaciones a la cita",
        )


# Manejo de eventos del ciclo de vida


@app.on_event("startup")
async def startup_event():
    """
    Ejecuta operaciones de inicialización al arrancar el API Gateway.

    Este método se invoca automáticamente al iniciar la aplicación FastAPI,
    registrando la configuración del servicio y los microservicios upstream
    disponibles para facilitar el debugging y la trazabilidad.
    """
    logger.info("=" * 60)
    logger.info("API Gateway (Facade Pattern) iniciando...")
    logger.info(f"Puerto: {config.PORT}")
    logger.info(f"CORS Origins: {config.CORS_ORIGINS}")
    logger.info("Patrón implementado: Facade (GoF - Structural)")
    logger.info("=" * 60)
    logger.info("Servicios upstream configurados:")
    logger.info(f"  Auth Service: {config.AUTH_SERVICE_URL}")
    logger.info(f"  Scheduling Service: {config.SCHEDULING_SERVICE_URL}")
    logger.info(f"  Notification Service: {config.NOTIFICATION_SERVICE_URL}")
    logger.info("=" * 60)


@app.on_event("shutdown")
async def shutdown_event():
    """
    Ejecuta operaciones de cierre al detener el API Gateway.

    Este método se invoca automáticamente al detener la aplicación,
    asegurando el cierre ordenado de las conexiones HTTP activas con
    los microservicios para evitar fugas de recursos.
    """
    logger.info("Cerrando API Gateway...")
    await http_client.aclose()
    logger.info("Conexiones HTTP cerradas correctamente")


# Manejo de excepciones


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """
    Maneja excepciones no capturadas a nivel global de la aplicación.

    Este manejador actúa como red de seguridad para capturar cualquier
    excepción no controlada, garantizando que el cliente siempre reciba
    una respuesta HTTP válida y estructurada, incluso ante errores inesperados.
    Esto mejora la robustez del sistema y facilita el debugging mediante
    registro detallado de errores.
    """
    logger.error(f"[GLOBAL HANDLER] Excepción no manejada: {str(exc)}", exc_info=True)

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal Server Error",
            "message": "Ha ocurrido un error inesperado en el servidor",
            "timestamp": datetime.now().isoformat(),
            "path": str(request.url),
        },
    )
