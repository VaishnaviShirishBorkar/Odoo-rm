from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


class CreateUserRequest(BaseModel):
    name: str
    email: EmailStr
    role: str = "employee"


class UpdateUserRequest(BaseModel):
    name: Optional[str] = None
    role: Optional[str] = None
    is_active: Optional[bool] = None


class UserListResponse(BaseModel):
    id: str
    name: str
    email: str
    role: str
    is_active: bool
    created_at: Optional[str] = None

    class Config:
        from_attributes = True
