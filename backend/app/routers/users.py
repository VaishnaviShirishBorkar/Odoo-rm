from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.user import CreateUserRequest, UpdateUserRequest
from app.services.user_service import UserService
from app.dependencies import get_current_user
from app.middleware.rbac import check_role
from app.models.user import UserRole

router = APIRouter(prefix="/api/users", tags=["User Management"])


@router.get("")
def list_users(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    check_role(current_user, UserRole.ADMIN)
    service = UserService(db)
    return service.list_users(current_user.company_id)


@router.post("")
def create_user(data: CreateUserRequest, db: Session = Depends(get_db),
                current_user=Depends(get_current_user)):
    check_role(current_user, UserRole.ADMIN)
    service = UserService(db)
    return service.create_user(
        company_id=current_user.company_id,
        name=data.name,
        email=data.email,
        role=data.role,
        manager_id=data.manager_id,
        creator_id=current_user.id
    )


@router.put("/{user_id}")
def update_user(user_id: str, data: UpdateUserRequest, db: Session = Depends(get_db),
                current_user=Depends(get_current_user)):
    check_role(current_user, UserRole.ADMIN)
    service = UserService(db)
    payload = data.model_dump(exclude_unset=True)
    return service.update_user(user_id=user_id, company_id=current_user.company_id, **payload)


@router.delete("/{user_id}")
def delete_user(user_id: str, db: Session = Depends(get_db),
                current_user=Depends(get_current_user)):
    check_role(current_user, UserRole.ADMIN)
    service = UserService(db)
    return service.deactivate_user(user_id=user_id, company_id=current_user.company_id)


@router.post("/{user_id}/resend-password")
def resend_password(user_id: str, db: Session = Depends(get_db),
                    current_user=Depends(get_current_user)):
    check_role(current_user, UserRole.ADMIN)
    service = UserService(db)
    return service.resend_password(user_id=user_id, company_id=current_user.company_id)
