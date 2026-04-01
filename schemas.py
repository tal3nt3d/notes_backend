"""Pydantic models."""

from pydantic import BaseModel, Field

class UserCreate(BaseModel):
    name: str
    password: str
    
class UserResponse(BaseModel):
    name: str
    is_admin: bool
    id: int
    class Config:
        from_attributes = True

class UserDashboardsResponse(BaseModel):
    user_id: int
    dashboard_id: int
    permission: str
    class Config:
        from_attributes = True

class DashboardCreate(BaseModel):
    title: str

class DashboardResponse(BaseModel):
    title: str
    owner_id: int
    class Config:
        from_attributes = True
    
class NoteCreate(BaseModel):
    title: str = Field(min_length=1, max_length=50)
    content: str = Field(min_length=1, max_length=2000)
    dashboard_id: int
    
class NoteResponse(BaseModel):
    title: str
    content: str
    dashboard_id: int
    class Config:
        from_attributes = True
        
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"