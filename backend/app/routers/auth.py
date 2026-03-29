from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.auth import (
    CompanySignupRequest, SigninRequest, ForgotPasswordRequest,
    ChangePasswordRequest, SetupAccountRequest, VerifyOTPRequest,
)
from app.services.auth_service import AuthService
from app.dependencies import get_current_user

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/signup")
def signup(data: CompanySignupRequest, db: Session = Depends(get_db)):
    service = AuthService(db)
    return service.signup(
        company_name=data.company_name,
        admin_name=data.admin_name,
        email=data.email,
        password=data.password,
        confirm_password=data.confirm_password,
        base_currency=data.base_currency
    )


@router.post("/signin")
def signin(data: SigninRequest, db: Session = Depends(get_db)):
    service = AuthService(db)
    return service.signin(email=data.email, password=data.password)


@router.post("/verify-otp")
def verify_otp(data: VerifyOTPRequest, db: Session = Depends(get_db)):
    service = AuthService(db)
    return service.verify_otp(email=data.email, otp=data.otp, session_token=data.session_token)


@router.post("/setup-account")
def setup_account(data: SetupAccountRequest, db: Session = Depends(get_db)):
    service = AuthService(db)
    return service.setup_account(token=data.token, password=data.password, confirm_password=data.confirm_password)


@router.post("/forgot-password")
def forgot_password(data: ForgotPasswordRequest, db: Session = Depends(get_db)):
    service = AuthService(db)
    return service.forgot_password(email=data.email)


@router.put("/change-password")
def change_password(data: ChangePasswordRequest, db: Session = Depends(get_db),
                    current_user=Depends(get_current_user)):
    service = AuthService(db)
    return service.change_password(
        user=current_user,
        old_password=data.old_password,
        new_password=data.new_password,
        confirm_password=data.confirm_password
    )


@router.get("/me")
def get_me(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    from app.repositories.company_repository import CompanyRepository
    company = CompanyRepository(db).get_by_id(current_user.company_id)
    return {
        "id": str(current_user.id),
        "name": current_user.name,
        "email": current_user.email,
        "role": current_user.role.value,
        "company_id": str(current_user.company_id),
        "company_name": company.name if company else "",
        "base_currency": company.base_currency if company else "INR",
        "is_active": current_user.is_active
    }
