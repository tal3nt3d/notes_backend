"""Kafka producer."""

import json
import asyncio
from typing import Optional
from aiokafka import AIOKafkaProducer
from config import settings
import logging

logger = logging.getLogger(__name__)


class KafkaEventProducer:
    """Kafka producer for sending events."""
    _instance: Optional['KafkaEventProducer'] = None
    _producer: Optional[AIOKafkaProducer] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    async def start(self):
        """Start Kafka producer."""
        if self._producer is None:
            self._producer = AIOKafkaProducer(
                bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
                value_serializer=lambda v: json.dumps(v, default=str).encode('utf-8')
            )
            await self._producer.start()
            logger.info("Kafka producer started")
    
    async def stop(self):
        """Stop Kafka producer."""
        if self._producer:
            await self._producer.stop()
            logger.info("Kafka producer stopped")
    
    async def send_event(self, event_data: dict):
        """Send event to Kafka topic."""
        if not self._producer:
            await self.start()
        
        try:
            await self._producer.send(
                topic=settings.KAFKA_TOPIC,
                value=event_data
            )
            logger.debug(f"Event sent: {event_data.get('event_type')}")
        except Exception as e:
            logger.error(f"Failed to send event to Kafka: {e}")
    
    async def send_event_sync(self, event_data: dict):
        """Synchronous wrapper for send_event."""
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        
        return await self.send_event(event_data)


kafka_producer = KafkaEventProducer()