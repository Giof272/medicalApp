import asyncio
import logging
from typing import Callable, Dict, List, Any
from datetime import datetime

logger = logging.getLogger(__name__)


class EventManager:
    """
    Implementa el patron Observer para gestion de eventos.
    
    Define una dependencia uno-a-muchos entre objetos donde cuando el sujeto
    cambia de estado, todos sus observadores son notificados automaticamente.
    Permite desacoplamiento, extensibilidad y comunicacion asincrona.
    """

    def __init__(self):
        """
        Inicializa el gestor de eventos con un diccionario vacio.
        
        El diccionario almacena tipos de eventos como claves y listas de
        callbacks como valores.
        """
        self._subscribers: Dict[str, List[Callable]] = {}
        logger.info("EventManager inicializado")

    def subscribe(self, event_type: str, callback: Callable) -> None:
        """
        Registra un callback observador para un tipo de evento especifico.
        
        El callback sera invocado automaticamente cuando se notifique
        un evento del tipo especificado.
        """
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []

        self._subscribers[event_type].append(callback)
        logger.info(
            f"Callback registrado para evento '{event_type}'. "
            f"Total de suscriptores: {len(self._subscribers[event_type])}"
        )

    def unsubscribe(self, event_type: str, callback: Callable) -> None:
        """
        Elimina un callback especifico de un tipo de evento.
        
        Registra una advertencia si el callback no se encuentra en la lista.
        """
        if event_type in self._subscribers:
            try:
                self._subscribers[event_type].remove(callback)
                logger.info(f"Callback desuscrito del evento '{event_type}'")
            except ValueError:
                logger.warning(
                    f"Callback no encontrado en suscriptores del evento '{event_type}'"
                )

    async def notify(self, event_type: str, data: Dict[str, Any]) -> None:
        """
        Notifica a todos los observers suscritos a un evento.

        Características importantes:
        1. Asíncrono: No bloquea el flujo principal.
        2. Fire-and-forget: Usa asyncio.create_task() para ejecutar en background.
        3. Tolerante a fallos: Si un observer falla, los demás continúan ejecutándose.

        Args:
            event_type: Tipo de evento que ocurrió
            data: Payload con información del evento

        Ejemplo:
            await event_manager.notify("APPOINTMENT_CREATED", {
                "appointment_id": 123,
                "patient_id": 456,
                "doctor_id": 789,
                "timestamp": "2024-12-20T10:00:00"
            })
        """
        if event_type not in self._subscribers:
            logger.debug(f"No hay suscriptores para el evento '{event_type}'")
            return

        subscribers_count = len(self._subscribers[event_type])
        logger.info(
            f"Notificando evento '{event_type}' a {subscribers_count} observer(s)"
        )

        # Enriquecer datos del evento con metadata
        enriched_data = {
            **data,
            "event_type": event_type,
            "timestamp": datetime.now().isoformat(),
            "source": "scheduling_service",
        }

        # Ejecutar callbacks de forma asincrona y no bloqueante
        tasks = []
        for callback in self._subscribers[event_type]:
            task = asyncio.create_task(
                self._safe_callback_execution(callback, enriched_data)
            )
            tasks.append(task)

        # Esperar a que todos los callbacks terminen
        await asyncio.gather(*tasks, return_exceptions=True)

    async def _safe_callback_execution(
        self, callback: Callable, data: Dict[str, Any]
    ) -> None:
        """
        Ejecuta un callback de forma segura manejando excepciones.
        
        Garantiza que si un observador falla no afecte a los demas.
        Ejecuta callbacks asincronos directamente y sincronos en thread pool.
        """
        try:
            if asyncio.iscoroutinefunction(callback):
                await callback(data)
            else:
                await asyncio.get_event_loop().run_in_executor(None, callback, data)

            logger.debug(f"Callback {callback.__name__} ejecutado exitosamente")

        except Exception as e:
            logger.error(
                f"Error ejecutando callback {callback.__name__}: {str(e)}",
                exc_info=True,
            )


# Instancia singleton del gestor de eventos
_event_manager_instance: EventManager = None


def get_event_manager() -> EventManager:
    """
    Retorna la instancia singleton del EventManager.
    
    Asegura que todas las partes del servicio utilicen la misma
    instancia del gestor de eventos.
    """
    global _event_manager_instance
    if _event_manager_instance is None:
        _event_manager_instance = EventManager()
    return _event_manager_instance
