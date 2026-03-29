from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


class CreateUserRequest(BaseModel):
    name: str
    email: EmailStr
    role: str = "employee"
    manager_id: Optional[str] = None


class UpdateUserRequest(BaseModel):
    name: Optional[str] = None
    role: Optional[str] = None
    manager_id: Optional[str] = None
    is_active: Optional[bool] = None


class UserListResponse(BaseModel):
    id: str
    name: str
    email: str
    role: str
    manager_id: Optional[str] = None
    manager_name: Optional[str] = None
    is_active: bool
    created_at: Optional[str] = None

    class Config:
        from_attributes = True
