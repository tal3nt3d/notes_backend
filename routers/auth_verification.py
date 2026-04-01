"""Auth verification for Nginx."""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer
from redis_client import redis_client
from auth import get_current_user

auth_router = APIRouter(tags=["auth-verify"])
security = HTTPBearer(auto_error=False)


@auth_router.get("/auth/verify")
async def verify_auth(token: str = Depends(security)):
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="No token provided")
    
    if token.scheme != "Bearer":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authentication scheme")
    
    token_value = token.credentials
    key = f"token:{token_value}"
    
    user_id = redis_client.get(key)
    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token")
    
    from auth import TOKEN_EXPIRE_MINUTES
    from datetime import timedelta
    redis_client.expire(key, timedelta(minutes=TOKEN_EXPIRE_MINUTES))
    
    return {"user_id": user_id}