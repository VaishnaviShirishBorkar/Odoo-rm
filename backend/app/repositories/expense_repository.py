from typing import Optional, List
from uuid import UUID
from sqlalchemy.orm import Session, joinedload
from app.models.expense import Expense, ExpenseStatus
from app.models.audit_log import AuditLog


class ExpenseRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, **kwargs) -> Expense:
        expense = Expense(**kwargs)
        self.db.add(expense)
        self.db.commit()
        self.db.refresh(expense)
        return expense

    def get_by_id(self, expense_id: UUID) -> Optional[Expense]:
        return self.db.query(Expense).options(
            joinedload(Expense.employee),
            joinedload(Expense.approval_steps),
            joinedload(Expense.audit_logs)
        ).filter(Expense.id == expense_id).first()

    def get_employee_expenses(self, employee_id: UUID, status_filter: Optional[str] = None) -> List[Expense]:
        query = self.db.query(Expense).options(
            joinedload(Expense.employee)
        ).filter(Expense.employee_id == employee_id)

        if status_filter:
            query = query.filter(Expense.status == status_filter)

        return query.order_by(Expense.created_at.desc()).all()

    def get_company_expenses(self, company_id: UUID, status_filter: Optional[str] = None) -> List[Expense]:
        query = self.db.query(Expense).options(
            joinedload(Expense.employee)
        ).filter(Expense.company_id == company_id)

        if status_filter:
            query = query.filter(Expense.status == status_filter)

        return query.order_by(Expense.created_at.desc()).all()

    def update(self, expense: Expense, commit: bool = True, **kwargs) -> Expense:
        for key, value in kwargs.items():
            if hasattr(expense, key):
                setattr(expense, key, value)
        if commit:
            self.db.commit()
            self.db.refresh(expense)
        else:
            self.db.flush()
        return expense

    def add_audit_log(self, expense_id: UUID, actor_id: UUID, action: str,
                      details: str = None, commit: bool = True) -> AuditLog:
        log = AuditLog(
            expense_id=expense_id,
            actor_id=actor_id,
            action=action,
            details=details
        )
        self.db.add(log)
        if commit:
            self.db.commit()
        else:
            self.db.flush()
        return log
