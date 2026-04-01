"""Authorization."""

import uuid
from datetime import timedelta
from fastapi import HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from redis_client import redis_client
from db import User
from db_session import get_db

TOKEN_EXPIRE_MINUTES = 30
SECURITY_SCHEME = HTTPBearer()

def create_token(user_id: int) -> str:
    token = str(uuid.uuid4())
    key = f"token:{token}"
    
    redis_client.setex(
        key,
        timedelta(minutes=TOKEN_EXPIRE_MINUTES),
        str(user_id)
    )
    return token

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(SECURITY_SCHEME)) -> int:
    token = credentials.credentials
    key = f"token:{token}"
    
    user_id = redis_client.get(key)
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    redis_client.expire(key, timedelta(minutes=TOKEN_EXPIRE_MINUTES))
    return int(user_id)

def get_current_user(user_id: int = Depends(verify_token), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user