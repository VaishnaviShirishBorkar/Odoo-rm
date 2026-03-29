from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.approval import CreateApprovalRuleRequest, UpdateApprovalRuleRequest
from app.services.approval_service import ApprovalService
from app.services.admin_analytics_service import AdminAnalyticsService
from app.dependencies import get_current_user
from app.middleware.rbac import check_role
from app.models.user import UserRole

router = APIRouter(prefix="/api/admin", tags=["Admin"])


# ─────────────────────────────────────────────────────────
# Approval Rules (existing)
# ─────────────────────────────────────────────────────────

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


# ─────────────────────────────────────────────────────────
# Analytics — Overview KPIs
# ─────────────────────────────────────────────────────────

@router.get("/analytics/overview")
def analytics_overview(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    check_role(current_user, UserRole.ADMIN)
    svc = AdminAnalyticsService(db)
    return svc.get_overview_kpis(current_user.company_id)


# ─────────────────────────────────────────────────────────
# Analytics — Monthly Trend
# ─────────────────────────────────────────────────────────

@router.get("/analytics/monthly-trend")
def analytics_monthly_trend(
    months: int = Query(12, ge=1, le=24),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    check_role(current_user, UserRole.ADMIN)
    svc = AdminAnalyticsService(db)
    return svc.get_monthly_trend(current_user.company_id, months)


# ─────────────────────────────────────────────────────────
# Analytics — Category Breakdown
# ─────────────────────────────────────────────────────────

@router.get("/analytics/category-breakdown")
def analytics_category_breakdown(
    db: Session = Depends(get_db), current_user=Depends(get_current_user)
):
    check_role(current_user, UserRole.ADMIN)
    svc = AdminAnalyticsService(db)
    return svc.get_category_breakdown(current_user.company_id)


# ─────────────────────────────────────────────────────────
# Analytics — Top Spenders
# ─────────────────────────────────────────────────────────

@router.get("/analytics/top-spenders")
def analytics_top_spenders(
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    check_role(current_user, UserRole.ADMIN)
    svc = AdminAnalyticsService(db)
    return svc.get_top_spenders(current_user.company_id, limit)


# ─────────────────────────────────────────────────────────
# Analytics — Employee Spending Summary
# ─────────────────────────────────────────────────────────

@router.get("/analytics/employee-summary")
def analytics_employee_summary(
    db: Session = Depends(get_db), current_user=Depends(get_current_user)
):
    check_role(current_user, UserRole.ADMIN)
    svc = AdminAnalyticsService(db)
    return svc.get_employee_spending_summary(current_user.company_id)


# ─────────────────────────────────────────────────────────
# All Expenses (admin view)
# ─────────────────────────────────────────────────────────

@router.get("/expenses")
def admin_list_expenses(
    status: str = Query(None),
    category: str = Query(None),
    search: str = Query(None),
    date_from: str = Query(None),
    date_to: str = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    check_role(current_user, UserRole.ADMIN)
    svc = AdminAnalyticsService(db)
    return svc.get_all_expenses(
        company_id=current_user.company_id,
        status=status,
        category=category,
        search=search,
        date_from=date_from,
        date_to=date_to,
        page=page,
        limit=limit,
    )


# ─────────────────────────────────────────────────────────
# Audit Trail
# ─────────────────────────────────────────────────────────

@router.get("/audit-trail")
def admin_audit_trail(
    action: str = Query(None),
    search: str = Query(None),
    date_from: str = Query(None),
    date_to: str = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(30, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    check_role(current_user, UserRole.ADMIN)
    svc = AdminAnalyticsService(db)
    return svc.get_audit_trail(
        company_id=current_user.company_id,
        action=action,
        search=search,
        date_from=date_from,
        date_to=date_to,
        page=page,
        limit=limit,
    )


# ─────────────────────────────────────────────────────────
# System Health
# ─────────────────────────────────────────────────────────

@router.get("/system-health")
def admin_system_health(
    db: Session = Depends(get_db), current_user=Depends(get_current_user)
):
    check_role(current_user, UserRole.ADMIN)
    svc = AdminAnalyticsService(db)
    return svc.get_system_health(current_user.company_id)


# ─────────────────────────────────────────────────────────
# Distinct Categories helper
# ─────────────────────────────────────────────────────────

@router.get("/categories")
def admin_categories(
    db: Session = Depends(get_db), current_user=Depends(get_current_user)
):
    check_role(current_user, UserRole.ADMIN)
    svc = AdminAnalyticsService(db)
    return svc.get_categories(current_user.company_id)
