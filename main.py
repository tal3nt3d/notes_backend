"""Entry point."""

from fastapi import FastAPI
from db import Base
from db_session import engine
from routers.users import user_router
from routers.dashboard import dashboard_router
from routers.notes import notes_router
from routers.auth_verification import auth_router
from routers.admin import router as admin_router
from kafka_service.kafka_producer import kafka_producer
from kafka_service.kafka_consumer import consumer
import logging
from contextlib import asynccontextmanager
from admin import setup_admin

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup/shutdown events."""
    # Startup
    logging.info("Starting up...")
    
    # Create database tables
    Base.metadata.create_all(bind=engine)
    
    # Start Kafka producer
    await kafka_producer.start()
    
    logger.info("Starting Kafka consumer...")
    try:
        await consumer.start()
        logger.info("✓ Kafka consumer started")
    except Exception as e:
        logger.error(f"Failed to start consumer: {e}", exc_info=True)
    
    yield
    
    # Shutdown
    logging.info("Shutting down...")
    await kafka_producer.stop()
    await consumer.stop()


Base.metadata.create_all(bind=engine)

app = FastAPI(lifespan=lifespan)

setup_admin(app)

app.include_router(user_router)
app.include_router(dashboard_router)
app.include_router(notes_router)
app.include_router(auth_router)
app.include_router(admin_router)

@app.get("/")
def read_root():
    return {"message": "Hello World!"}

@app.get("/health")
def read_health():
    return {"status": "OK"}