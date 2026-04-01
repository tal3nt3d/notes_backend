"""Event service for logging events to Kafka."""

from typing import Optional, Dict, Any
from fastapi import Request
from kafka_service.event_types import Event, EventType
from kafka_service.kafka_producer import kafka_producer
import logging
import asyncio

logger = logging.getLogger(__name__)


class EventService:
    """Service for logging events."""
    
    @staticmethod
    async def log_event(
        event_type: EventType,
        user_id: Optional[int] = None,
        user_name: Optional[str] = None,
        data: Optional[Dict[str, Any]] = None,
        request: Optional[Request] = None
    ):
        """Log event to Kafka."""
        try:
            logger.debug(f"Logging event: {event_type}")
            
            # Get client info from request if available
            ip_address = None
            user_agent = None
            if request:
                ip_address = request.client.host if request.client else None
                user_agent = request.headers.get("user-agent")
            
            # Create event
            event = Event(
                event_type=event_type,
                user_id=user_id,
                user_name=user_name,
                data=data or {},
                ip_address=ip_address,
                user_agent=user_agent
            )
            
            # Send to Kafka
            await kafka_producer.send_event(event.dict())
            logger.info(f"Event sent: {event_type}")
            
        except Exception as e:
            logger.error(f"Failed to log event {event_type}: {e}", exc_info=True)
    
    @staticmethod
    def log_event_sync(
        event_type: EventType,
        user_id: Optional[int] = None,
        user_name: Optional[str] = None,
        data: Optional[Dict[str, Any]] = None,
        request: Optional[Request] = None
    ):
        """Synchronous wrapper for log_event."""
        try:
            # Получаем текущий запущенный цикл событий
            loop = asyncio.get_running_loop()
        except RuntimeError:
            # Нет запущенного цикла, создаем новый
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            return loop.run_until_complete(
                EventService.log_event(event_type, user_id, user_name, data, request)
            )
        else:
            # Цикл уже запущен, создаем задачу
            asyncio.create_task(
                EventService.log_event(event_type, user_id, user_name, data, request)
            )