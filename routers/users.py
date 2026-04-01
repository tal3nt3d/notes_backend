"""Users routes."""

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from pydantic import BaseModel
from db_session import get_db
from db import User
from services.users import UserService
from schemas import UserCreate, TokenResponse
from auth import get_current_user
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

user_router = APIRouter(prefix="/users", tags=["Users"])

@user_router.post("/register", response_model=TokenResponse)
def register(user: UserCreate, request: Request, db: Session = Depends(get_db)):
    user_service = UserService(db, request)
    return user_service.register_user(user.name, user.password)

@user_router.post("/login", response_model=TokenResponse)
def login(user: UserCreate, request: Request, db: Session = Depends(get_db)):
    user_service = UserService(db, request)
    return user_service.login(user.name, user.password)

@user_router.post("/logout")
def logout(credentials: HTTPAuthorizationCredentials = Depends(HTTPBearer()), request: Request = None, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    token = credentials.credentials
    user_service = UserService(db, request)
    user_service.logout(token, user.id, user.name)
    return None
