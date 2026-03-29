from pydantic import BaseModel, EmailStr
from typing import Optional


class CompanySignupRequest(BaseModel):
    company_name: str
    admin_name: str
    email: EmailStr
    password: str
    confirm_password: str
    base_currency: str = "INR"


class SigninRequest(BaseModel):
    email: EmailStr
    password: str


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str
    confirm_password: str


class SetupAccountRequest(BaseModel):
    token: str
    password: str
    confirm_password: str


class VerifyOTPRequest(BaseModel):
    email: EmailStr
    otp: str
    session_token: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: "UserResponse"


class UserResponse(BaseModel):
    id: str
    name: str
    email: str
    role: str
    manager_id: Optional[str] = None
    manager_name: Optional[str] = None
    company_id: str
    company_name: str
    base_currency: str
    is_active: bool

    class Config:
        from_attributes = True


TokenResponse.model_rebuild()
