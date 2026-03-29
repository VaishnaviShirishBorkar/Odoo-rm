from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.approval import CreateApprovalRuleRequest, UpdateApprovalRuleRequest
from app.services.approval_service import ApprovalService
from app.dependencies import get_current_user
from app.middleware.rbac import check_role
from app.models.user import UserRole

router = APIRouter(prefix="/api/admin", tags=["Admin"])


@router.get("/approval-rules")
def list_rules(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    check_role(current_user, UserRole.ADMIN)
    service = ApprovalService(db)
    return service.list_rules(current_user.company_id)


@router.post("/approval-rules")
def create_rule(data: CreateApprovalRuleRequest, db: Session = Depends(get_db),
                current_user=Depends(get_current_user)):
    check_role(current_user, UserRole.ADMIN)
    service = ApprovalService(db)
    return service.create_rule(current_user.company_id, data.model_dump())


@router.put("/approval-rules/{rule_id}")
def update_rule(rule_id: str, data: UpdateApprovalRuleRequest, db: Session = Depends(get_db),
                current_user=Depends(get_current_user)):
    check_role(current_user, UserRole.ADMIN)
    service = ApprovalService(db)
    return service.update_rule(rule_id, current_user.company_id, data.model_dump(exclude_unset=True))


@router.delete("/approval-rules/{rule_id}")
def delete_rule(rule_id: str, db: Session = Depends(get_db),
                current_user=Depends(get_current_user)):
    check_role(current_user, UserRole.ADMIN)
    service = ApprovalService(db)
    return service.delete_rule(rule_id, current_user.company_id)
