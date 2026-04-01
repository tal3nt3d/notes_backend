"""Users services."""

from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session
from db_session import get_db
from repositories.users import UserRepository, verify_password
from auth import create_token
from services.events import EventService
from kafka_service.event_types import EventType

class UserService:
    def __init__(self, db: Session, request: Request = None):
        self.db = db
        self.request = request
        self.user_repository = UserRepository(db)
    
    def register_user(self, name: str, password: str) -> dict:
        user = self.user_repository.get_user_by_name(name)
        if user:
            raise HTTPException(status_code=400, detail="User already exists")
        user = self.user_repository.create_user(name, password)
        token = create_token(user.id)
        EventService.log_event_sync(
            event_type=EventType.USER_REGISTERED,
            user_id=user.id,
            user_name=user.name,
            data={"name": name},
            request=self.request
        )
        return {"access_token": token, "token_type": "bearer"}
    
    def login(self, name: str, password: str) -> dict:
        user = self.user_repository.get_user_by_name(name)
        if not user:
            EventService.log_event_sync(
                event_type=EventType.AUTH_FAILED,
                user_name=name,
                data={"reason": "User not found"},
                request=self.request
            )
            raise HTTPException(status_code=404, detail="User not found")
        if not verify_password(password, user.password):
            EventService.log_event_sync(
                event_type=EventType.AUTH_FAILED,
                user_id=user.id,
                user_name=user.name,
                data={"reason": "Invalid password"},
                request=self.request
            )
            raise HTTPException(status_code=400, detail="Invalid password")
        token = create_token(user.id)
        EventService.log_event_sync(
            event_type=EventType.USER_LOGIN,
            user_id=user.id,
            user_name=user.name,
            request=self.request
        )
        return {"access_token": token, "token_type": "bearer"}
    
    def logout(self, token: str, user_id: int, user_name: str):
        from redis_client import redis_client
        key = f"token:{token}"
        redis_client.delete(key)
        EventService.log_event_sync(
            event_type=EventType.USER_LOGOUT,
            user_id=user_id,
            user_name=user_name,
            request=self.request
        )
