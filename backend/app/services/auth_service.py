import re
import logging
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.repositories.user_repository import UserRepository
from app.repositories.company_repository import CompanyRepository
from app.models.user import UserRole
from app.models.invite_token import InviteToken
from app.models.otp_verification import OTPVerification
from app.utils.security import (
    hash_password, verify_password, create_access_token,
    create_refresh_token, create_otp_session_token,
    generate_random_password, generate_otp, hash_otp,
    verify_otp as verify_otp_hash, decode_token,
)
from app.services.email_service import EmailService

logger = logging.getLogger(__name__)

PASSWORD_PATTERN = re.compile(r"^(?=.*[A-Z])(?=.*\d).{8,}$")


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

        # Admin users require OTP verification
        if user.role == UserRole.ADMIN:
            otp_plain = generate_otp()
            otp_hashed = hash_otp(otp_plain)

            # Clear old OTPs for this user
            self.db.query(OTPVerification).filter(
                OTPVerification.user_id == user.id
            ).delete()

            otp_record = OTPVerification(
                user_id=user.id,
                otp_hash=otp_hashed,
                expires_at=datetime.utcnow() + timedelta(minutes=5),
                attempts=0
            )
            self.db.add(otp_record)
            self.db.commit()

            # Send OTP via email
            try:
                email_service = EmailService()
                email_service.send_otp_email(user.email, user.name, otp_plain)
            except Exception:
                logger.exception("Failed to send OTP email to %s", user.email)

            session_token = create_otp_session_token({"sub": str(user.id), "company_id": str(user.company_id)})

            return {
                "requires_otp": True,
                "session_token": session_token,
                "message": "Verification code sent to your email"
            }

        # Non-admin users: direct login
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

    def verify_otp(self, email: str, otp: str, session_token: str):
        # Validate session token
        payload = decode_token(session_token)
        if not payload or payload.get("type") != "otp_session":
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired session")

        user_id = payload.get("sub")
        user = self.user_repo.get_by_email(email)
        if not user or str(user.id) != user_id:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid session")

        # Find the latest OTP record
        otp_record = self.db.query(OTPVerification).filter(
            OTPVerification.user_id == user.id
        ).order_by(OTPVerification.created_at.desc()).first()

        if not otp_record:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No verification code found. Please sign in again.")

        if otp_record.attempts >= 5:
            raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="Too many attempts. Please sign in again.")

        if datetime.utcnow() > otp_record.expires_at:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Verification code has expired. Please sign in again.")

        if not verify_otp_hash(otp, otp_record.otp_hash):
            otp_record.attempts += 1
            self.db.commit()
            remaining = 5 - otp_record.attempts
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid verification code. {remaining} attempt(s) remaining."
            )

        # OTP valid — clean up and issue tokens
        self.db.delete(otp_record)
        self.db.commit()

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

    def setup_account(self, token: str, password: str, confirm_password: str):
        if password != confirm_password:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Passwords do not match")

        if not PASSWORD_PATTERN.match(password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Password must be at least 8 characters with at least 1 uppercase letter and 1 digit"
            )

        invite = self.db.query(InviteToken).filter(InviteToken.token == token).first()
        if not invite:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid invite link")

        if invite.used:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="This invite link has already been used")

        if datetime.utcnow() > invite.expires_at:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="This invite link has expired. Please request a new one.")

        user = self.user_repo.get_by_id(invite.user_id)
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        hashed = hash_password(password)
        self.user_repo.update(user, hashed_password=hashed, is_active=True)

        invite.used = True
        self.db.commit()

        return {"message": "Account set up successfully. You can now sign in."}

    def forgot_password(self, email: str):
        user = self.user_repo.get_by_email(email)
        if not user:
            return {"message": "If the email exists, a new password has been sent"}

        new_password = generate_random_password()
        hashed = hash_password(new_password)
        self.user_repo.update(user, hashed_password=hashed)

        return {
            "message": "A new password has been sent to your email",
            "temp_password": new_password
        }

    def change_password(self, user, old_password: str, new_password: str, confirm_password: str):
        if new_password != confirm_password:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Passwords do not match")

        if not verify_password(old_password, user.hashed_password):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Current password is incorrect")

        hashed = hash_password(new_password)
        self.user_repo.update(user, hashed_password=hashed)

        return {"message": "Password changed successfully"}
