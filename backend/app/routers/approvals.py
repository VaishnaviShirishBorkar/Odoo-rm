from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.approval import ApproveRejectRequest
from app.services.approval_service import ApprovalService
from app.dependencies import get_current_user
from app.middleware.rbac import check_role
from app.models.user import UserRole

router = APIRouter(prefix="/api/approvals", tags=["Approvals"])


@router.get("")
def get_pending_approvals(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    check_role(current_user, UserRole.MANAGER, UserRole.ADMIN)
    service = ApprovalService(db)
    return service.get_pending_approvals(current_user.id)


@router.post("/{step_id}/approve")
def approve(step_id: str, data: ApproveRejectRequest = None,
            db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    check_role(current_user, UserRole.MANAGER, UserRole.ADMIN)
    service = ApprovalService(db)
    remarks = data.remarks if data else None
    return service.approve_step(step_id, current_user.id, remarks)


@router.post("/{step_id}/reject")
def reject(step_id: str, data: ApproveRejectRequest = None,
           db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    check_role(current_user, UserRole.MANAGER, UserRole.ADMIN)
    service = ApprovalService(db)
    remarks = data.remarks if data else None
    return service.reject_step(step_id, current_user.id, remarks)
