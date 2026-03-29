from datetime import datetime
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.repositories.approval_repository import ApprovalRepository
from app.repositories.expense_repository import ExpenseRepository
from app.repositories.user_repository import UserRepository
from app.models.expense import ExpenseStatus
from app.models.approval_step import StepStatus
from app.models.approval_rule import ApprovalType


class ApprovalService:
    def __init__(self, db: Session):
        self.db = db
        self.approval_repo = ApprovalRepository(db)
        self.expense_repo = ExpenseRepository(db)
        self.user_repo = UserRepository(db)

    # === Rule Management (Admin) ===

    def create_rule(self, company_id, data: dict):
        rule = self.approval_repo.create_rule(
            company_id=company_id,
            name=data["name"],
            approval_type=data.get("approval_type", "sequential"),
            approval_percentage=data.get("approval_percentage")
        )

        for approver in data.get("approvers", []):
            self.approval_repo.add_approver_to_rule(
                rule_id=rule.id,
                approver_id=approver["approver_id"],
                step_order=approver.get("step_order", 0),
                is_required=approver.get("is_required", True)
            )

        return self._format_rule(self.approval_repo.get_rule_by_id(rule.id))

    def list_rules(self, company_id):
        rules = self.approval_repo.get_company_rules(company_id)
        return [self._format_rule(r) for r in rules]

    def update_rule(self, rule_id, company_id, data: dict):
        rule = self.approval_repo.get_rule_by_id(rule_id)
        if not rule or str(rule.company_id) != str(company_id):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Rule not found")

        update = {}
        if data.get("name"):
            update["name"] = data["name"]
        if data.get("approval_type"):
            update["approval_type"] = data["approval_type"]
        if data.get("approval_percentage") is not None:
            update["approval_percentage"] = data["approval_percentage"]
        if data.get("is_active") is not None:
            update["is_active"] = data["is_active"]

        if update:
            rule = self.approval_repo.update_rule(rule, **update)

        if data.get("approvers") is not None:
            self.approval_repo.delete_rule_approvers(rule.id)
            for approver in data["approvers"]:
                self.approval_repo.add_approver_to_rule(
                    rule_id=rule.id,
                    approver_id=approver["approver_id"],
                    step_order=approver.get("step_order", 0),
                    is_required=approver.get("is_required", True)
                )

        return self._format_rule(self.approval_repo.get_rule_by_id(rule.id))

    def delete_rule(self, rule_id, company_id):
        rule = self.approval_repo.get_rule_by_id(rule_id)
        if not rule or str(rule.company_id) != str(company_id):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Rule not found")

        self.approval_repo.delete_rule(rule_id)
        return {"message": "Rule deleted"}

    # === Workflow Engine ===

    def submit_expense(self, expense_id, employee_id, company_id):
        expense = self.expense_repo.get_by_id(expense_id)
        if not expense:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Expense not found")
        if str(expense.employee_id) != str(employee_id):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your expense")
        if expense.status != ExpenseStatus.DRAFT:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only drafts can be submitted")

        # Convert currency
        from app.services.currency_service import CurrencyService
        currency_svc = CurrencyService()
        from app.repositories.company_repository import CompanyRepository
        company = CompanyRepository(self.db).get_by_id(company_id)
        base_currency = company.base_currency if company else "INR"

        if expense.currency.upper() != base_currency.upper():
            try:
                result = currency_svc.convert(float(expense.amount), expense.currency, base_currency)
                self.expense_repo.update(expense,
                    converted_amount=result["converted_amount"],
                    conversion_rate=result["rate"]
                )
            except Exception:
                self.expense_repo.update(expense, converted_amount=float(expense.amount), conversion_rate=1.0)
        else:
            self.expense_repo.update(expense, converted_amount=float(expense.amount), conversion_rate=1.0)

        # Load active approval rule
        rule = self.approval_repo.get_active_rule(company_id)
        if not rule or not rule.approvers:
            # No rule: auto-approve
            self.expense_repo.update(expense, status=ExpenseStatus.APPROVED)
            self.expense_repo.add_audit_log(expense.id, employee_id, "SUBMITTED", "Submitted")
            self.expense_repo.add_audit_log(expense.id, employee_id, "AUTO_APPROVED", "No approval rule configured")
            return {"message": "Expense auto-approved (no rules configured)", "status": "approved"}

        # Create approval steps based on rule type
        self.expense_repo.update(expense, status=ExpenseStatus.PENDING)
        self.expense_repo.add_audit_log(expense.id, employee_id, "SUBMITTED", "Submitted for approval")

        sorted_approvers = sorted(rule.approvers, key=lambda a: a.step_order)

        if rule.approval_type == ApprovalType.SEQUENTIAL:
            for i, approver_config in enumerate(sorted_approvers):
                self.approval_repo.create_step(
                    expense_id=expense.id,
                    approver_id=approver_config.approver_id,
                    step_order=approver_config.step_order,
                    is_required=approver_config.is_required,
                    is_active=(i == 0)  # Only first step is active
                )
        else:
            # Parallel or percentage: all active
            for approver_config in sorted_approvers:
                self.approval_repo.create_step(
                    expense_id=expense.id,
                    approver_id=approver_config.approver_id,
                    step_order=approver_config.step_order,
                    is_required=approver_config.is_required,
                    is_active=True
                )

        return {"message": "Expense submitted for approval", "status": "pending"}

    def get_pending_approvals(self, approver_id):
        steps = self.approval_repo.get_pending_steps_for_approver(approver_id)
        results = []
        for step in steps:
            exp = step.expense
            if exp:
                results.append({
                    "step_id": str(step.id),
                    "expense_id": str(exp.id),
                    "title": exp.title,
                    "employee_name": exp.employee.name if exp.employee else "",
                    "employee_email": exp.employee.email if exp.employee else "",
                    "category": exp.category,
                    "amount": float(exp.amount),
                    "currency": exp.currency,
                    "converted_amount": float(exp.converted_amount) if exp.converted_amount else None,
                    "expense_date": str(exp.expense_date),
                    "status": exp.status.value,
                    "submitted_at": str(exp.updated_at),
                })
        return results

    def approve_step(self, step_id, approver_id, remarks=None):
        return self._decide_step(step_id, approver_id, StepStatus.APPROVED, remarks)

    def reject_step(self, step_id, approver_id, remarks=None):
        return self._decide_step(step_id, approver_id, StepStatus.REJECTED, remarks)

    def _decide_step(self, step_id, approver_id, decision: StepStatus, remarks=None):
        step = self.approval_repo.get_step_by_id(step_id)
        if not step:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Approval step not found")
        if str(step.approver_id) != str(approver_id):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your approval step")
        if step.status != StepStatus.PENDING:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Already decided")
        if not step.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Step not yet active")

        self.approval_repo.update_step(step,
            status=decision,
            remarks=remarks,
            decided_at=datetime.utcnow(),
            is_active=False
        )

        expense = step.expense
        action = "APPROVED" if decision == StepStatus.APPROVED else "REJECTED"
        self.expense_repo.add_audit_log(expense.id, approver_id, action, remarks)

        # Evaluate workflow state
        self._evaluate_workflow(expense)

        updated_expense = self.expense_repo.get_by_id(expense.id)
        return {"message": f"Step {action.lower()}", "expense_status": updated_expense.status.value}

    def _evaluate_workflow(self, expense):
        steps = self.approval_repo.get_expense_steps(expense.id)
        if not steps:
            return

        # Determine rule type from company
        rule = self.approval_repo.get_active_rule(expense.company_id)
        if not rule:
            return

        total = len(steps)
        approved_count = sum(1 for s in steps if s.status == StepStatus.APPROVED)
        rejected_count = sum(1 for s in steps if s.status == StepStatus.REJECTED)
        pending_count = sum(1 for s in steps if s.status == StepStatus.PENDING)

        if rule.approval_type == ApprovalType.SEQUENTIAL:
            # If a required approver rejects -> reject entire expense
            for s in steps:
                if s.status == StepStatus.REJECTED and s.is_required:
                    self.expense_repo.update(expense, status=ExpenseStatus.REJECTED)
                    # Skip remaining steps
                    for remaining in steps:
                        if remaining.status == StepStatus.PENDING:
                            self.approval_repo.update_step(remaining, status=StepStatus.SKIPPED, is_active=False)
                    return

            # Activate next pending step
            if approved_count > 0 and pending_count > 0:
                for s in sorted(steps, key=lambda x: x.step_order):
                    if s.status == StepStatus.PENDING and not s.is_active:
                        self.approval_repo.update_step(s, is_active=True)
                        return

            # All done
            if pending_count == 0:
                if rejected_count > 0:
                    self.expense_repo.update(expense, status=ExpenseStatus.REJECTED)
                else:
                    self.expense_repo.update(expense, status=ExpenseStatus.APPROVED)

        elif rule.approval_type == ApprovalType.PARALLEL:
            # Check required approvers
            for s in steps:
                if s.status == StepStatus.REJECTED and s.is_required:
                    self.expense_repo.update(expense, status=ExpenseStatus.REJECTED)
                    for remaining in steps:
                        if remaining.status == StepStatus.PENDING:
                            self.approval_repo.update_step(remaining, status=StepStatus.SKIPPED, is_active=False)
                    return

            if pending_count == 0:
                self.expense_repo.update(expense, status=ExpenseStatus.APPROVED if approved_count > 0 else ExpenseStatus.REJECTED)

        elif rule.approval_type == ApprovalType.PERCENTAGE:
            threshold = (rule.approval_percentage or 50) / 100.0
            if approved_count / total >= threshold:
                self.expense_repo.update(expense, status=ExpenseStatus.APPROVED)
                for remaining in steps:
                    if remaining.status == StepStatus.PENDING:
                        self.approval_repo.update_step(remaining, status=StepStatus.SKIPPED, is_active=False)
            elif rejected_count / total > (1 - threshold):
                self.expense_repo.update(expense, status=ExpenseStatus.REJECTED)
                for remaining in steps:
                    if remaining.status == StepStatus.PENDING:
                        self.approval_repo.update_step(remaining, status=StepStatus.SKIPPED, is_active=False)

    def _format_rule(self, rule):
        return {
            "id": str(rule.id),
            "name": rule.name,
            "approval_type": rule.approval_type.value if hasattr(rule.approval_type, 'value') else rule.approval_type,
            "approval_percentage": rule.approval_percentage,
            "is_active": rule.is_active,
            "approvers": [
                {
                    "id": str(a.id),
                    "approver_id": str(a.approver_id),
                    "approver_name": a.approver.name if a.approver else "",
                    "approver_email": a.approver.email if a.approver else "",
                    "step_order": a.step_order,
                    "is_required": a.is_required
                }
                for a in (rule.approvers or [])
            ],
            "created_at": str(rule.created_at)
        }
