from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.repositories.user_repository import UserRepository
from app.repositories.company_repository import CompanyRepository
from app.models.user import UserRole
from app.utils.security import hash_password, verify_password, create_access_token, create_refresh_token, generate_random_password


class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.user_repo = UserRepository(db)
        self.company_repo = CompanyRepository(db)

    def signup(self, company_name: str, admin_name: str, email: str,
               password: str, confirm_password: str, base_currency: str):
        if password != confirm_password:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Passwords do not match")

        existing = self.user_repo.get_by_email(email)
        if existing:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

        company = self.company_repo.create(name=company_name, base_currency=base_currency)

        hashed = hash_password(password)
        user = self.user_repo.create(
            company_id=company.id,
            name=admin_name,
            email=email,
            hashed_password=hashed,
            role=UserRole.ADMIN
        )

        access_token = create_access_token({"sub": str(user.id), "company_id": str(company.id), "role": user.role.value})
        refresh_token = create_refresh_token({"sub": str(user.id)})

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "user": {
                "id": str(user.id),
                "name": user.name,
                "email": user.email,
                "role": user.role.value,
                "manager_id": str(user.manager_id) if user.manager_id else None,
                "manager_name": user.manager.name if user.manager else None,
                "company_id": str(company.id),
                "company_name": company.name,
                "base_currency": company.base_currency,
                "is_active": user.is_active
            }
        }

    def signin(self, email: str, password: str):
        user = self.user_repo.get_by_email(email)
        if not user or not verify_password(password, user.hashed_password):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")

        if not user.is_active:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is deactivated")

        company = self.company_repo.get_by_id(user.company_id)
        access_token = create_access_token({"sub": str(user.id), "company_id": str(user.company_id), "role": user.role.value})
        refresh_token = create_refresh_token({"sub": str(user.id)})

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "user": {
                "id": str(user.id),
                "name": user.name,
                "email": user.email,
                "role": user.role.value,
                "manager_id": str(user.manager_id) if user.manager_id else None,
                "manager_name": user.manager.name if user.manager else None,
                "company_id": str(user.company_id),
                "company_name": company.name if company else "",
                "base_currency": company.base_currency if company else "INR",
                "is_active": user.is_active
            }
        }

    def forgot_password(self, email: str):
        user = self.user_repo.get_by_email(email)
        if not user:
            return {"message": "If the email exists, a new password has been sent"}

        new_password = generate_random_password()
        hashed = hash_password(new_password)
        self.user_repo.update(user, hashed_password=hashed)

        # In production, send email here
        return {
            "message": "A new password has been sent to your email",
            "temp_password": new_password  # Remove in production
        }

    def change_password(self, user, old_password: str, new_password: str, confirm_password: str):
        if new_password != confirm_password:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Passwords do not match")

        if not verify_password(old_password, user.hashed_password):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Current password is incorrect")

        hashed = hash_password(new_password)
        self.user_repo.update(user, hashed_password=hashed)

        return {"message": "Password changed successfully"}
