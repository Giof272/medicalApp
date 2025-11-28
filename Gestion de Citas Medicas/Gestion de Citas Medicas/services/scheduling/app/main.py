from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import appointment
from app.database import init_db
import logging

# Configuración de logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

# Inicializacion de la aplicacion
app = FastAPI(
    title="Scheduling Service - Medical Appointment System",
    description="Servicio de gestion de citas medicas implementando patrones GoF",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Configuracion de CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registro de routers
app.include_router(appointment.router, prefix="/api/v1")


@app.on_event("startup")
async def startup_event():
    logger.info("Inicializando base de datos...")
    init_db()
    logger.info("Base de datos inicializada correctamente")
    logger.info("Scheduling Service iniciado correctamente")
    logger.info("Patrones implementados: Builder, Strategy, Observer")


@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Scheduling Service detenido")


@app.get("/")
async def root():
    return {
        "service": "Scheduling Service",
        "status": "operational",
        "patterns": {
            "creational": ["Builder"],
            "behavioral": ["Strategy"],
            "structural": [],
        },
        "documentation": "/docs",
    }
