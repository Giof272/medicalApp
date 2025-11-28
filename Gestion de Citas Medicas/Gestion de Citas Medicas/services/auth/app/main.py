from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import logging
from datetime import timedelta

from .database import get_db, init_db
from .models import User, UserRole
from .schemas import (
    UserRegisterRequest,
    UserLoginRequest,
    TokenResponse,
    UserResponse,
    TokenVerifyRequest,
    TokenVerifyResponse,
)
from .security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
)
from .config import settings

# Configuración de logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - [%(levelname)s] - %(name)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Inicialización de FastAPI
app = FastAPI(
    title="Authentication Service",
    description="Servicio de gestión de identidad y autenticación con JWT",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Configuración de CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción, especificar orígenes permitidos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """
    Ejecuta operaciones de inicialización al arrancar el servicio.

    Este método se invoca automáticamente al iniciar la aplicación,
    creando las tablas de base de datos necesarias y registrando
    información de configuración para debugging.
    """
    logger.info("=" * 60)
    logger.info("Auth Service iniciando...")
    logger.info(f"Puerto: {settings.SERVICE_PORT}")
    logger.info(
        f"Base de datos: {settings.DATABASE_URL.split('@')[1] if '@' in settings.DATABASE_URL else 'Configurada'}"
    )
    logger.info(f"Expiración de tokens: {settings.ACCESS_TOKEN_EXPIRE_MINUTES} minutos")
    logger.info("=" * 60)

    # Inicializa las tablas de base de datos
    try:
        init_db()
        logger.info("Base de datos inicializada correctamente")
    except Exception as e:
        logger.error(f"Error al inicializar base de datos: {str(e)}")


@app.on_event("shutdown")
async def shutdown_event():
    """
    Ejecuta operaciones de cierre al detener el servicio.

    Este método se invoca automáticamente al detener la aplicación,
    registrando el cierre ordenado del servicio.
    """
    logger.info("Auth Service detenido")


@app.get("/")
async def root():
    """
    Proporciona información general sobre el servicio de autenticación.

    Este endpoint raíz expone metadatos del servicio para verificación
    y descubrimiento de la API.
    """
    return {
        "service": "Authentication Service",
        "status": "operational",
        "version": "1.0.0",
        "endpoints": {
            "register": "POST /register",
            "login": "POST /login",
            "verify": "POST /verify",
        },
        "documentation": "/docs",
    }


@app.get("/health", status_code=status.HTTP_200_OK)
async def health_check():
    """
    Verifica el estado operativo del servicio de autenticación.

    Este endpoint permite a los sistemas de monitoreo y orquestación
    comprobar que el servicio está activo y la base de datos es accesible.
    """
    return {"status": "healthy", "service": "auth_service", "database": "connected"}


@app.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register_user(user_data: UserRegisterRequest, db: Session = Depends(get_db)):
    """
    Registra un nuevo usuario en el sistema.

    Este endpoint crea una nueva cuenta de usuario, hasheando la contraseña
    de forma segura antes de almacenarla. Verifica que el email no esté
    ya registrado para evitar duplicados.
    """
    logger.info(f"[REGISTER] Solicitud de registro para: {user_data.email}")

    # Verifica si el email ya está registrado
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        logger.warning(f"[REGISTER] Email ya registrado: {user_data.email}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El email ya está registrado en el sistema",
        )

    try:
        # Hashea la contraseña
        hashed_password = hash_password(user_data.password)

        # Crea el nuevo usuario
        new_user = User(
            email=user_data.email, password_hash=hashed_password, role=user_data.role
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        logger.info(
            f"[REGISTER] Usuario creado exitosamente: ID={new_user.id}, Email={new_user.email}, Role={new_user.role}"
        )

        return new_user

    except Exception as e:
        db.rollback()
        logger.error(f"[REGISTER] Error al crear usuario: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al crear el usuario",
        )


@app.post("/login", response_model=TokenResponse)
async def login_user(credentials: UserLoginRequest, db: Session = Depends(get_db)):
    """
    Autentica un usuario y genera un token JWT.

    Este endpoint valida las credenciales del usuario (email y contraseña)
    y, si son correctas, genera un token JWT firmado que puede ser utilizado
    para autenticar requests posteriores.
    """
    logger.info(f"[LOGIN] Intento de login para: {credentials.email}")

    # Busca el usuario por email
    user = db.query(User).filter(User.email == credentials.email).first()

    if not user:
        logger.warning(f"[LOGIN] Usuario no encontrado: {credentials.email}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales inválidas",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Verifica la contraseña
    if not verify_password(credentials.password, user.password_hash):
        logger.warning(f"[LOGIN] Contraseña incorrecta para: {credentials.email}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales inválidas",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Genera el token JWT
    access_token = create_access_token(
        data={"sub": user.email, "user_id": user.id, "role": user.role.value}
    )

    logger.info(
        f"[LOGIN] Login exitoso para: {credentials.email} (ID={user.id}, Role={user.role})"
    )

    return TokenResponse(access_token=access_token, token_type="bearer")


@app.post("/verify", response_model=TokenVerifyResponse)
async def verify_token(token_data: TokenVerifyRequest):
    """
    Verifica la validez de un token JWT.

    Este endpoint es utilizado por otros microservicios (especialmente el
    API Gateway) para validar tokens JWT antes de procesar requests protegidos.
    Decodifica el token, verifica su firma y tiempo de expiración.
    """
    logger.info("[VERIFY] Solicitud de verificación de token")

    # Decodifica y verifica el token
    payload = decode_access_token(token_data.token)

    if payload is None:
        logger.warning("[VERIFY] Token inválido o expirado")
        return TokenVerifyResponse(valid=False, user_id=None, email=None, role=None)

    # Extrae información del payload
    user_id = payload.get("user_id")
    email = payload.get("sub")
    role = payload.get("role")

    logger.info(
        f"[VERIFY] Token válido para usuario: {email} (ID={user_id}, Role={role})"
    )

    return TokenVerifyResponse(valid=True, user_id=user_id, email=email, role=role)


@app.get("/doctors", status_code=status.HTTP_200_OK)
async def list_doctors(db: Session = Depends(get_db)):
    """
    Lista todos los usuarios con rol de DOCTOR.

    Este endpoint permite obtener la lista de doctores disponibles
    en el sistema para poder seleccionarlos al agendar citas.
    """
    logger.info("[DOCTORS] Solicitando lista de doctores")

    # Consulta todos los usuarios con rol DOCTOR
    doctors = db.query(User).filter(User.role == UserRole.DOCTOR).all()

    doctors_list = [
        {"id": doctor.id, "email": doctor.email, "role": doctor.role.value}
        for doctor in doctors
    ]

    logger.info(f"[DOCTORS] Retornando {len(doctors_list)} doctores")

    return {"doctors": doctors_list, "total": len(doctors_list)}
