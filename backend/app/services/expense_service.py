import os
from decimal import Decimal
from sqlalchemy.orm import Session
from fastapi import HTTPException, status, UploadFile
from app.repositories.expense_repository import ExpenseRepository
from app.models.expense import ExpenseStatus
from app.config import get_settings

settings = get_settings()


class ExpenseService:
    def __init__(self, db: Session):
        self.db = db
        self.expense_repo = ExpenseRepository(db)

    def create_expense(self, employee_id, company_id, data: dict):
        expense = self.expense_repo.create(
            company_id=company_id,
            employee_id=employee_id,
            title=data["title"],
            description=data.get("description"),
            expense_date=data["expense_date"],
            category=data["category"],
            paid_by=data.get("paid_by", "cash"),
            amount=data["amount"],
            currency=data.get("currency", "INR"),
            status=ExpenseStatus.DRAFT
        )

        self.expense_repo.add_audit_log(expense.id, employee_id, "CREATED", "Expense draft created")

        return self._format_expense(expense)

    def update_expense(self, expense_id, employee_id, data: dict):
        expense = self.expense_repo.get_by_id(expense_id)
        if not expense:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Expense not found")

        if str(expense.employee_id) != str(employee_id):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your expense")

        if expense.status != ExpenseStatus.DRAFT:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only draft expenses can be edited")

        update_data = {k: v for k, v in data.items() if v is not None}
        expense = self.expense_repo.update(expense, **update_data)
        self.expense_repo.add_audit_log(expense.id, employee_id, "UPDATED", "Expense updated")

        return self._format_expense(expense)

    def get_expense(self, expense_id, user):
        expense = self.expense_repo.get_by_id(expense_id)
        if not expense:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Expense not found")

        if str(expense.company_id) != str(user.company_id):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")

        return self._format_expense_detail(expense)

    def list_expenses(self, employee_id, status_filter=None):
        expenses = self.expense_repo.get_employee_expenses(employee_id, status_filter)
        return [self._format_expense(e) for e in expenses]

    def get_summary(self, employee_id):
        expenses = self.expense_repo.get_employee_expenses(employee_id)
        summary = {
            "draft_count": 0, "draft_total": 0.0,
            "submitted_count": 0, "submitted_total": 0.0,
            "pending_count": 0, "pending_total": 0.0,
            "approved_count": 0, "approved_total": 0.0,
            "rejected_count": 0, "rejected_total": 0.0
        }
        for e in expenses:
            s = e.status.value
            amt = float(e.converted_amount or e.amount)
            summary[f"{s}_count"] += 1
            summary[f"{s}_total"] += amt

        return summary

    async def upload_receipt(self, expense_id, employee_id, file: UploadFile):
        expense = self.expense_repo.get_by_id(expense_id)
        if not expense:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Expense not found")

        if str(expense.employee_id) != str(employee_id):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your expense")

        upload_dir = settings.UPLOAD_DIR
        os.makedirs(upload_dir, exist_ok=True)

        from app.utils.helpers import generate_filename
        filename = generate_filename(file.filename)
        filepath = os.path.join(upload_dir, filename)

        content = await file.read()
        with open(filepath, "wb") as f:
            f.write(content)

        self.expense_repo.update(expense, receipt_url=f"/uploads/{filename}")
        return {"receipt_url": f"/uploads/{filename}", "filename": filename}

    def _format_expense(self, expense):
        return {
            "id": str(expense.id),
            "employee_name": expense.employee.name if expense.employee else "",
            "title": expense.title,
            "expense_date": str(expense.expense_date),
            "category": expense.category,
            "paid_by": expense.paid_by,
            "amount": float(expense.amount),
            "currency": expense.currency,
            "converted_amount": float(expense.converted_amount) if expense.converted_amount else None,
            "status": expense.status.value,
            "created_at": str(expense.created_at),
        }

    def _format_expense_detail(self, expense):
        result = self._format_expense(expense)
        result["description"] = expense.description
        result["receipt_url"] = expense.receipt_url
        result["conversion_rate"] = float(expense.conversion_rate) if expense.conversion_rate else None
        result["employee_email"] = expense.employee.email if expense.employee else ""
        result["updated_at"] = str(expense.updated_at)
        result["approval_steps"] = [
            {
                "id": str(s.id),
                "approver_name": s.approver.name if s.approver else "",
                "approver_email": s.approver.email if s.approver else "",
                "step_order": s.step_order,
                "is_required": s.is_required,
                "status": s.status.value,
                "remarks": s.remarks,
                "decided_at": str(s.decided_at) if s.decided_at else None
            }
            for s in (expense.approval_steps or [])
        ]
        result["audit_logs"] = [
            {
                "id": str(log.id),
                "actor_name": log.actor.name if log.actor else "",
                "action": log.action,
                "details": log.details,
                "created_at": str(log.created_at)
            }
            for log in (expense.audit_logs or [])
        ]
        return result
