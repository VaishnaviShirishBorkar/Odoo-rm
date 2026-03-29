from typing import List, Optional
from uuid import UUID
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.models.user import User
from app.repositories.user_repository import UserRepository


class HierarchyService:
    def __init__(self, db: Session):
        self.db = db
        self.user_repo = UserRepository(db)

    def get_manager(self, user_id: UUID) -> Optional[User]:
        user = self.user_repo.get_by_id(user_id)
        if not user or not user.manager_id:
            return None
        return self.user_repo.get_by_id(user.manager_id)

    def get_approval_chain(self, user_id: UUID) -> List[User]:
        user = self.user_repo.get_by_id(user_id)
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        chain: List[User] = []
        visited = {str(user.id)}
        current = user

        while current.manager_id:
            manager = self.user_repo.get_by_id(current.manager_id)
            if not manager:
                break

            manager_key = str(manager.id)
            if manager_key in visited:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Circular reporting hierarchy detected"
                )

            visited.add(manager_key)
            chain.append(manager)
            current = manager

        return chain

    def validate_manager_assignment(self, user: User, manager_id: Optional[UUID]) -> Optional[User]:
        if manager_id is None:
            root_user = self.user_repo.get_root_user(user.company_id)
            if root_user and str(root_user.id) != str(user.id):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Only one root user can exist per company"
                )
            return None

        if str(user.id) == str(manager_id):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User cannot report to themselves")

        manager = self.user_repo.get_by_id(manager_id)
        if not manager or str(manager.company_id) != str(user.company_id):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Manager not found in the same company")

        visited = {str(user.id)}
        current = manager

        while current:
            current_key = str(current.id)
            if current_key in visited:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Circular reporting hierarchy detected"
                )

            visited.add(current_key)
            if not current.manager_id:
                break
            current = self.user_repo.get_by_id(current.manager_id)

        return manager
