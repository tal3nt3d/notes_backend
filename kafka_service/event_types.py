"""Event types for Kafka."""

from enum import Enum
from datetime import datetime
from typing import Any, Dict, Optional
from pydantic import BaseModel, Field


class EventType(str, Enum):
    
    USER_REGISTERED = "user.registered"
    USER_LOGIN = "user.login"
    USER_LOGOUT = "user.logout"
    
    DASHBOARD_CREATED = "dashboard.created"
    DASHBOARD_UPDATED = "dashboard.updated"
    DASHBOARD_DELETED = "dashboard.deleted"
    
    DASHBOARD_SHARED = "dashboard.shared"
    DASHBOARD_ACCESS_REVOKED = "dashboard.access_revoked"
    
    NOTE_CREATED = "note.created"
    NOTE_UPDATED = "note.updated"
    NOTE_DELETED = "note.deleted"
    NOTE_MOVED = "note.moved"
    
    ERROR_OCCURRED = "error.occurred"
    AUTH_FAILED = "auth.failed"


class Event(BaseModel):
    
    event_id: str = Field(default_factory=lambda: f"{datetime.utcnow().timestamp()}")
    event_type: EventType
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    user_id: Optional[int] = None
    user_name: Optional[str] = None
    data: Dict[str, Any] = Field(default_factory=dict)
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }