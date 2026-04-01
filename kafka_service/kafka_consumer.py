"""Kafka consumer for storing events in MongoDB."""

import json
import asyncio
from aiokafka import AIOKafkaConsumer
from motor.motor_asyncio import AsyncIOMotorClient
from config import settings
import logging

logger = logging.getLogger(__name__)


class KafkaEventConsumer:
    """Kafka consumer that stores events in MongoDB."""
    def __init__(self):
        self.consumer = None
        self.mongo_client = None
        self.db = None
        self.collection = None
    
    async def start(self):
        """Start Kafka consumer and MongoDB connection."""
        # Connect to MongoDB
        logger.info("Starting Kafka consumer initialization...")
        logger.info(f"Connecting to MongoDB at {settings.mongodb_url}")
        self.mongo_client = AsyncIOMotorClient(settings.mongodb_url)
        self.db = self.mongo_client[settings.MONGODB_DB]
        self.collection = self.db["events"]
        
        # Create index for better query performance
        await self.collection.create_index("timestamp")
        await self.collection.create_index("event_type")
        await self.collection.create_index("user_id")
        await self.collection.create_index([("timestamp", -1)])
        
        # Setup Kafka consumer
        self.consumer = AIOKafkaConsumer(
            settings.KAFKA_TOPIC,
            bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
            value_deserializer=lambda v: json.loads(v.decode('utf-8')),
            auto_offset_reset='earliest',
            enable_auto_commit=True,
            group_id='event-consumer-group'
        )
        
        await self.consumer.start()
        logger.info("Kafka consumer started")
        
        # Start consuming
        asyncio.create_task(self.consume())
    
    async def consume(self):
        """Consume events from Kafka and store in MongoDB."""
        try:
            async for msg in self.consumer:
                try:
                    event = msg.value
                    
                    # Store in MongoDB
                    result = await self.collection.insert_one(event)
                    logger.debug(f"Event stored in MongoDB: {event.get('event_id')}")
                    
                except Exception as e:
                    logger.error(f"Failed to store event in MongoDB: {e}")
                    
        except Exception as e:
            logger.error(f"Kafka consumer error: {e}")
    
    async def stop(self):
        """Stop Kafka consumer."""
        if self.consumer:
            await self.consumer.stop()
        if self.mongo_client:
            self.mongo_client.close()
        logger.info("Kafka consumer stopped")


# Global consumer instance
consumer = KafkaEventConsumer()