import logging
from datetime import datetime, timedelta
from uuid import UUID
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.repositories.user_repository import UserRepository
from app.models.user import UserRole
from app.models.invite_token import InviteToken
from app.utils.security import hash_password, generate_invite_token
from app.services.email_service import EmailService
from app.services.hierarchy_service import HierarchyService

logger = logging.getLogger(__name__)

FRONTEND_URL = "http://localhost:5173"


class UserService:
    def __init__(self, db: Session):
        self.db = db
        self.user_repo = UserRepository(db)
        self.hierarchy_service = HierarchyService(db)
        self.email_service = EmailService()

    def create_user(self, company_id, name: str, email: str, role: str, manager_id=None, creator_id=None):
        existing = self.user_repo.get_by_email_and_company(email, company_id)
        if existing:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User with this email already exists in your company")

        # Create user with placeholder password; they will set their own via invite link
        placeholder_hash = hash_password(generate_invite_token())
        user_role = UserRole(role) if role in [r.value for r in UserRole] else UserRole.EMPLOYEE
        resolved_manager_id = self._normalize_manager_id(manager_id)
        root_user = self.user_repo.get_root_user(company_id)
        if root_user and resolved_manager_id is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="manager_id is required when creating a new user"
            )

        try:
            user = self.user_repo.create(
                company_id=company_id,
                name=name,
                email=email,
                hashed_password=placeholder_hash,
                role=user_role,
                manager_id=resolved_manager_id,
                commit=False
            )
            manager = self.hierarchy_service.validate_manager_assignment(user, resolved_manager_id)
            self.db.flush()
        except Exception:
            self.db.rollback()
            raise

        # Generate invite token
        token_str = generate_invite_token()
        invite = InviteToken(
            user_id=user.id,
            token=token_str,
            expires_at=datetime.utcnow() + timedelta(hours=24)
        )
        self.db.add(invite)
        self.db.commit()
        self.db.refresh(user)

        invite_url = f"{FRONTEND_URL}/setup-account?token={token_str}"

        response = {
            "user": {
                "id": str(user.id),
                "name": user.name,
                "email": user.email,
                "role": user.role.value,
                "manager_id": str(user.manager_id) if user.manager_id else None,
                "manager_name": manager.name if manager else None,
                "is_active": user.is_active,
                "created_at": str(user.created_at) if user.created_at else None
            }
        }

        try:
            self.email_service.send_invite_email(user.email, user.name, invite_url)
            response.update({
                "message": "User created and invite email sent",
                "email_sent": True
            })
        except Exception as exc:
            logger.exception("Invite email failed for user %s", user.email)
            response.update({
                "message": "User created, but the invite email could not be sent",
                "email_sent": False,
                "email_error": str(exc),
                "invite_url": invite_url
            })

        return response

    def list_users(self, company_id):
        users = self.user_repo.get_company_users(company_id)
        return [
            {
                "id": str(u.id),
                "name": u.name,
                "email": u.email,
                "role": u.role.value,
                "manager_id": str(u.manager_id) if u.manager_id else None,
                "manager_name": u.manager.name if u.manager else None,
                "is_active": u.is_active,
                "created_at": str(u.created_at) if u.created_at else None
            }
            for u in users
        ]

    def update_user(self, user_id, company_id, **kwargs):
        user = self.user_repo.get_by_id(user_id)
        if not user or str(user.company_id) != str(company_id):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        update_data = {}
        if kwargs.get("name"):
            update_data["name"] = kwargs["name"]
        if kwargs.get("role"):
            update_data["role"] = UserRole(kwargs["role"])
        if "manager_id" in kwargs:
            update_data["manager_id"] = self._normalize_manager_id(kwargs["manager_id"])
        if kwargs.get("is_active") is not None:
            update_data["is_active"] = kwargs["is_active"]

        manager = None
        if "manager_id" in update_data:
            manager = self.hierarchy_service.validate_manager_assignment(user, update_data["manager_id"])

        user = self.user_repo.update(user, **update_data)
        return {
            "id": str(user.id),
            "name": user.name,
            "email": user.email,
            "role": user.role.value,
            "manager_id": str(user.manager_id) if user.manager_id else None,
            "manager_name": manager.name if manager else (user.manager.name if user.manager else None),
            "is_active": user.is_active,
            "created_at": str(user.created_at) if user.created_at else None
        }

    def _normalize_manager_id(self, manager_id):
        if manager_id in (None, ""):
            return None
        try:
            return UUID(str(manager_id))
        except (TypeError, ValueError):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid manager_id")

    def deactivate_user(self, user_id, company_id):
        user = self.user_repo.get_by_id(user_id)
        if not user or str(user.company_id) != str(company_id):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        self.user_repo.deactivate(user)
        return {"message": "User deactivated successfully"}

    def resend_invite(self, user_id, company_id):
        user = self.user_repo.get_by_id(user_id)
        if not user or str(user.company_id) != str(company_id):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        # Invalidate old tokens for this user
        self.db.query(InviteToken).filter(
            InviteToken.user_id == user.id,
            InviteToken.used == False
        ).update({"used": True})

        # Generate new invite token
        token_str = generate_invite_token()
        invite = InviteToken(
            user_id=user.id,
            token=token_str,
            expires_at=datetime.utcnow() + timedelta(hours=24)
        )
        self.db.add(invite)
        self.db.commit()

        invite_url = f"{FRONTEND_URL}/setup-account?token={token_str}"

        try:
            self.email_service.send_invite_email(user.email, user.name, invite_url)
            return {
                "message": "New invite link generated and emailed",
                "email_sent": True
            }
        except Exception as exc:
            logger.exception("Invite resend failed for user %s", user.email)
            return {
                "message": "New invite link generated, but the email could not be sent",
                "email_sent": False,
                "email_error": str(exc),
                "invite_url": invite_url
            }
