from datetime import datetime, timedelta
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.models.expense import Expense, ExpenseStatus
from app.models.user import User, UserRole
from app.models.audit_log import AuditLog


class AdminAnalyticsService:
    def __init__(self, db: Session):
        self.db = db

    # ─────────────────────────────────────────────
    # System-wide KPIs
    # ─────────────────────────────────────────────
    def get_overview_kpis(self, company_id: str) -> dict:
        cid = str(company_id)

        total_expenses = (
            self.db.query(func.count(Expense.id))
            .filter(Expense.company_id == cid)
            .scalar() or 0
        )

        pending_count = (
            self.db.query(func.count(Expense.id))
            .filter(
                Expense.company_id == cid,
                Expense.status.in_([ExpenseStatus.SUBMITTED, ExpenseStatus.PENDING]),
            )
            .scalar() or 0
        )

        approved_count = (
            self.db.query(func.count(Expense.id))
            .filter(Expense.company_id == cid, Expense.status == ExpenseStatus.APPROVED)
            .scalar() or 0
        )

        rejected_count = (
            self.db.query(func.count(Expense.id))
            .filter(Expense.company_id == cid, Expense.status == ExpenseStatus.REJECTED)
            .scalar() or 0
        )

        decided = approved_count + rejected_count
        approval_rate = round((approved_count / decided * 100), 1) if decided > 0 else 0.0

        total_reimbursed = (
            self.db.query(func.coalesce(func.sum(Expense.converted_amount), 0))
            .filter(Expense.company_id == cid, Expense.status == ExpenseStatus.APPROVED)
            .scalar() or 0
        )

        # Average cycle time: days between created_at and the last approval step decided_at
        # Approximate: use updated_at of approved expenses
        approved_expenses = (
            self.db.query(Expense)
            .filter(Expense.company_id == cid, Expense.status == ExpenseStatus.APPROVED)
            .all()
        )
        cycle_times = []
        for e in approved_expenses:
            if e.created_at and e.updated_at:
                delta = (e.updated_at - e.created_at).total_seconds() / 86400
                cycle_times.append(delta)
        avg_cycle_time = round(sum(cycle_times) / len(cycle_times), 1) if cycle_times else 0.0

        total_users = (
            self.db.query(func.count(User.id))
            .filter(User.company_id == cid, User.is_active == True, User.role != UserRole.ADMIN)
            .scalar() or 0
        )

        return {
            "total_expenses": total_expenses,
            "pending_count": pending_count,
            "approved_count": approved_count,
            "rejected_count": rejected_count,
            "approval_rate": approval_rate,
            "total_reimbursed": float(total_reimbursed),
            "avg_cycle_time_days": avg_cycle_time,
            "total_users": total_users,
        }

    # ─────────────────────────────────────────────
    # Monthly Trend (last 12 months)
    # ─────────────────────────────────────────────
    def get_monthly_trend(self, company_id: str, months: int = 12) -> list:
        cid = str(company_id)
        rows = (
            self.db.query(
                func.date_trunc("month", Expense.created_at).label("month"),
                func.count(Expense.id).label("count"),
                func.coalesce(func.sum(Expense.converted_amount), 0).label("total"),
            )
            .filter(
                Expense.company_id == cid,
                Expense.created_at >= datetime.utcnow() - timedelta(days=months * 31),
            )
            .group_by(func.date_trunc("month", Expense.created_at))
            .order_by(func.date_trunc("month", Expense.created_at))
            .all()
        )
        return [
            {
                "month": r.month.strftime("%b %Y"),
                "count": r.count,
                "total": float(r.total),
            }
            for r in rows
        ]

    # ─────────────────────────────────────────────
    # Category Breakdown
    # ─────────────────────────────────────────────
    def get_category_breakdown(self, company_id: str) -> list:
        cid = str(company_id)
        rows = (
            self.db.query(
                Expense.category,
                func.count(Expense.id).label("count"),
                func.coalesce(func.sum(Expense.converted_amount), 0).label("total"),
            )
            .filter(Expense.company_id == cid)
            .group_by(Expense.category)
            .order_by(func.sum(Expense.converted_amount).desc())
            .all()
        )
        return [
            {"category": r.category, "count": r.count, "total": float(r.total)}
            for r in rows
        ]

    # ─────────────────────────────────────────────
    # Top Spenders
    # ─────────────────────────────────────────────
    def get_top_spenders(self, company_id: str, limit: int = 10) -> list:
        cid = str(company_id)
        rows = (
            self.db.query(
                User.id,
                User.name,
                User.email,
                User.role,
                func.count(Expense.id).label("expense_count"),
                func.coalesce(func.sum(Expense.converted_amount), 0).label("total_amount"),
                func.coalesce(func.avg(Expense.converted_amount), 0).label("avg_amount"),
            )
            .join(Expense, Expense.employee_id == User.id)
            .filter(
                User.company_id == cid,
                Expense.status == ExpenseStatus.APPROVED,
            )
            .group_by(User.id, User.name, User.email, User.role)
            .order_by(func.sum(Expense.converted_amount).desc())
            .limit(limit)
            .all()
        )
        return [
            {
                "user_id": str(r.id),
                "name": r.name,
                "email": r.email,
                "role": r.role.value if hasattr(r.role, "value") else r.role,
                "expense_count": r.expense_count,
                "total_amount": float(r.total_amount),
                "avg_amount": float(r.avg_amount),
            }
            for r in rows
        ]

    # ─────────────────────────────────────────────
    # Employee Spending Summary (per user)
    # ─────────────────────────────────────────────
    def get_employee_spending_summary(self, company_id: str) -> list:
        cid = str(company_id)
        rows = (
            self.db.query(
                User.id,
                User.name,
                User.email,
                User.role,
                User.is_active,
                func.count(Expense.id).label("total_expenses"),
                func.coalesce(
                    func.sum(Expense.converted_amount).filter(
                        Expense.status == ExpenseStatus.APPROVED
                    ),
                    0,
                ).label("approved_total"),
                func.coalesce(
                    func.sum(Expense.converted_amount).filter(
                        Expense.status.in_([ExpenseStatus.SUBMITTED, ExpenseStatus.PENDING])
                    ),
                    0,
                ).label("pending_total"),
            )
            .outerjoin(Expense, Expense.employee_id == User.id)
            .filter(User.company_id == cid)
            .group_by(User.id, User.name, User.email, User.role, User.is_active)
            .order_by(User.name)
            .all()
        )
        return [
            {
                "user_id": str(r.id),
                "name": r.name,
                "email": r.email,
                "role": r.role.value if hasattr(r.role, "value") else r.role,
                "is_active": r.is_active,
                "total_expenses": r.total_expenses,
                "approved_total": float(r.approved_total),
                "pending_total": float(r.pending_total),
            }
            for r in rows
        ]

    # ─────────────────────────────────────────────
    # All Expenses (admin view — paginated + filterable)
    # ─────────────────────────────────────────────
    def get_all_expenses(
        self,
        company_id: str,
        status: str = None,
        category: str = None,
        search: str = None,
        date_from: str = None,
        date_to: str = None,
        page: int = 1,
        limit: int = 20,
    ) -> dict:
        cid = str(company_id)
        q = (
            self.db.query(Expense)
            .join(User, Expense.employee_id == User.id)
            .filter(Expense.company_id == cid)
        )

        if status:
            try:
                q = q.filter(Expense.status == ExpenseStatus(status))
            except ValueError:
                pass

        if category:
            q = q.filter(Expense.category == category)

        if date_from:
            q = q.filter(Expense.expense_date >= date_from)

        if date_to:
            q = q.filter(Expense.expense_date <= date_to)

        if search:
            term = f"%{search}%"
            q = q.filter(
                (User.name.ilike(term))
                | (Expense.title.ilike(term))
                | (Expense.category.ilike(term))
            )

        total = q.count()
        expenses = (
            q.order_by(Expense.created_at.desc())
            .offset((page - 1) * limit)
            .limit(limit)
            .all()
        )

        return {
            "total": total,
            "page": page,
            "limit": limit,
            "pages": (total + limit - 1) // limit,
            "items": [self._format_expense_row(e) for e in expenses],
        }

    def _format_expense_row(self, e: Expense) -> dict:
        return {
            "id": str(e.id),
            "title": e.title,
            "category": e.category,
            "employee_name": e.employee.name if e.employee else "",
            "employee_email": e.employee.email if e.employee else "",
            "amount": float(e.amount),
            "currency": e.currency,
            "converted_amount": float(e.converted_amount) if e.converted_amount else float(e.amount),
            "expense_date": str(e.expense_date),
            "status": e.status.value,
            "paid_by": e.paid_by,
            "created_at": str(e.created_at),
            "receipt_url": e.receipt_url,
        }

    # ─────────────────────────────────────────────
    # Audit Trail (company-wide)
    # ─────────────────────────────────────────────
    def get_audit_trail(
        self,
        company_id: str,
        action: str = None,
        search: str = None,
        date_from: str = None,
        date_to: str = None,
        page: int = 1,
        limit: int = 30,
    ) -> dict:
        cid = str(company_id)
        q = (
            self.db.query(AuditLog)
            .join(Expense, AuditLog.expense_id == Expense.id)
            .join(User, AuditLog.actor_id == User.id)
            .filter(Expense.company_id == cid)
        )

        if action:
            q = q.filter(AuditLog.action == action.upper())

        if search:
            term = f"%{search}%"
            q = q.filter(
                (User.name.ilike(term))
                | (AuditLog.action.ilike(term))
                | (AuditLog.details.ilike(term))
            )

        if date_from:
            q = q.filter(AuditLog.created_at >= date_from)

        if date_to:
            q = q.filter(AuditLog.created_at <= date_to + " 23:59:59")

        total = q.count()
        logs = (
            q.order_by(AuditLog.created_at.desc())
            .offset((page - 1) * limit)
            .limit(limit)
            .all()
        )

        return {
            "total": total,
            "page": page,
            "limit": limit,
            "pages": (total + limit - 1) // limit,
            "items": [
                {
                    "id": str(log.id),
                    "actor_name": log.actor.name if log.actor else "Unknown",
                    "actor_email": log.actor.email if log.actor else "",
                    "action": log.action,
                    "details": log.details,
                    "expense_id": str(log.expense_id),
                    "expense_title": log.expense.title if log.expense else "",
                    "created_at": str(log.created_at),
                }
                for log in logs
            ],
        }

    # ─────────────────────────────────────────────
    # System Health Summary
    # ─────────────────────────────────────────────
    def get_system_health(self, company_id: str) -> dict:
        cid = str(company_id)

        # Recent audit activity (last 24h)
        yesterday = datetime.utcnow() - timedelta(days=1)
        recent_actions = (
            self.db.query(func.count(AuditLog.id))
            .join(Expense, AuditLog.expense_id == Expense.id)
            .filter(Expense.company_id == cid, AuditLog.created_at >= yesterday)
            .scalar() or 0
        )

        # Total audit events
        total_audit = (
            self.db.query(func.count(AuditLog.id))
            .join(Expense, AuditLog.expense_id == Expense.id)
            .filter(Expense.company_id == cid)
            .scalar() or 0
        )

        # Expenses with receipts (OCR processed)
        with_receipt = (
            self.db.query(func.count(Expense.id))
            .filter(Expense.company_id == cid, Expense.receipt_url.isnot(None))
            .scalar() or 0
        )

        total_exp = (
            self.db.query(func.count(Expense.id))
            .filter(Expense.company_id == cid)
            .scalar() or 0
        )

        ocr_coverage = round((with_receipt / total_exp * 100), 1) if total_exp > 0 else 0.0

        # Recent 10 audit entries for feed
        recent_logs = (
            self.db.query(AuditLog)
            .join(Expense, AuditLog.expense_id == Expense.id)
            .filter(Expense.company_id == cid)
            .order_by(AuditLog.created_at.desc())
            .limit(10)
            .all()
        )

        return {
            "recent_actions_24h": recent_actions,
            "total_audit_events": total_audit,
            "ocr_coverage_pct": ocr_coverage,
            "expenses_with_receipt": with_receipt,
            "total_expenses": total_exp,
            "recent_activity": [
                {
                    "id": str(log.id),
                    "actor_name": log.actor.name if log.actor else "Unknown",
                    "action": log.action,
                    "expense_title": log.expense.title if log.expense else "",
                    "created_at": str(log.created_at),
                }
                for log in recent_logs
            ],
        }

    # ─────────────────────────────────────────────
    # Distinct categories (for filter dropdowns)
    # ─────────────────────────────────────────────
    def get_categories(self, company_id: str) -> list:
        cid = str(company_id)
        rows = (
            self.db.query(Expense.category)
            .filter(Expense.company_id == cid)
            .distinct()
            .order_by(Expense.category)
            .all()
        )
        return [r.category for r in rows]
