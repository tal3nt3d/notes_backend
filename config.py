"""Configuration for app."""

from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """Application settings."""
    
    APP_NAME: str = "Notes App"
    DEBUG: bool = False
    SECRET_KEY: str
    
    POSTGRES_HOST: str = "postgres"
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "postgres"
    POSTGRES_DB: str = "notes_app"
    
    REDIS_HOST: str = "redis"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    
    MONGODB_HOST: str = "mongodb"
    MONGODB_PORT: int = 27017
    MONGODB_DB: str = "notes_logs"
    
    KAFKA_BOOTSTRAP_SERVERS: str = "kafka:9092"
    KAFKA_TOPIC: str = "notes-events"
    
    SESSION_EXPIRE_SECONDS: int = 86400
    
    @property
    def database_url(self) -> str:
        """Get PostgreSQL database URL."""
        return (
            f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )
    
    @property
    def redis_url(self) -> str:
        """Get Redis URL."""
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
    
    @property
    def mongodb_url(self) -> str:
        """Get MongoDB URL."""
        return f"mongodb://{self.MONGODB_HOST}:{self.MONGODB_PORT}"
    
    class Config:
        """Pydantic config."""
        
        env_file = ".env"
        case_sensitive = True

settings = Settings()