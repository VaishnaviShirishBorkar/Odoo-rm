from typing import Optional, List
from uuid import UUID
from sqlalchemy.orm import Session
from app.models.user import User, UserRole


class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, company_id: UUID, name: str, email: str, hashed_password: str,
               role: UserRole, manager_id: Optional[UUID] = None, commit: bool = True) -> User:
        user = User(
            company_id=company_id,
            name=name,
            email=email.lower(),
            hashed_password=hashed_password,
            role=role,
            manager_id=manager_id
        )
        self.db.add(user)
        if commit:
            self.db.commit()
            self.db.refresh(user)
        else:
            self.db.flush()
        return user

    def get_by_id(self, user_id: UUID) -> Optional[User]:
        return self.db.query(User).filter(User.id == user_id).first()

    def get_by_email(self, email: str) -> Optional[User]:
        return self.db.query(User).filter(User.email == email.lower()).first()

    def get_by_email_and_company(self, email: str, company_id: UUID) -> Optional[User]:
        return self.db.query(User).filter(
            User.email == email.lower(),
            User.company_id == company_id
        ).first()

    def get_company_users(self, company_id: UUID) -> List[User]:
        return self.db.query(User).filter(User.company_id == company_id).order_by(User.created_at.desc()).all()

    def get_root_user(self, company_id: UUID) -> Optional[User]:
        return self.db.query(User).filter(
            User.company_id == company_id,
            User.manager_id.is_(None)
        ).order_by(User.created_at.asc()).first()

    def get_company_managers(self, company_id: UUID) -> List[User]:
        return self.db.query(User).filter(
            User.company_id == company_id,
            User.role == UserRole.MANAGER,
            User.is_active == True
        ).all()

    def update(self, user: User, commit: bool = True, **kwargs) -> User:
        for key, value in kwargs.items():
            if hasattr(user, key):
                setattr(user, key, value)
        if commit:
            self.db.commit()
            self.db.refresh(user)
        else:
            self.db.flush()
        return user

    def deactivate(self, user: User) -> User:
        user.is_active = False
        self.db.commit()
        self.db.refresh(user)
        return user
