from datetime import datetime
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.repositories.approval_repository import ApprovalRepository
from app.repositories.expense_repository import ExpenseRepository
from app.repositories.user_repository import UserRepository
from app.models.expense import ExpenseStatus
from app.models.approval_step import ApprovalStepSource, StepStatus
from app.models.approval_rule import ApprovalType
from app.services.hierarchy_service import HierarchyService


class ApprovalService:
    def __init__(self, db: Session):
        self.db = db
        self.approval_repo = ApprovalRepository(db)
        self.expense_repo = ExpenseRepository(db)
        self.user_repo = UserRepository(db)
        self.hierarchy_service = HierarchyService(db)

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

        converted_amount = float(expense.amount)
        conversion_rate = 1.0
        if expense.currency.upper() != base_currency.upper():
            try:
                result = currency_svc.convert(float(expense.amount), expense.currency, base_currency)
                converted_amount = result["converted_amount"]
                conversion_rate = result["rate"]
            except Exception:
                pass

        rule = self.approval_repo.get_active_rule(company_id)
        workflow_type, hierarchy_steps, rule_steps = self._build_approval_plan(employee_id, rule)

        if not hierarchy_steps and not rule_steps:
            self.expense_repo.update(
                expense,
                converted_amount=converted_amount,
                conversion_rate=conversion_rate,
                status=ExpenseStatus.APPROVED,
                commit=False
            )
            self.expense_repo.add_audit_log(expense.id, employee_id, "SUBMITTED", "Submitted", commit=False)
            self.expense_repo.add_audit_log(
                expense.id,
                employee_id,
                "AUTO_APPROVED",
                "No hierarchy manager or approval rule configured",
                commit=False
            )
            self.db.commit()
            return {"message": "Expense auto-approved (no approvers configured)", "status": "approved"}

        self.expense_repo.update(
            expense,
            converted_amount=converted_amount,
            conversion_rate=conversion_rate,
            status=ExpenseStatus.PENDING,
            commit=False
        )
        self.expense_repo.add_audit_log(expense.id, employee_id, "SUBMITTED", "Submitted for approval", commit=False)

        for index, step_data in enumerate(hierarchy_steps):
            self.approval_repo.create_step(
                expense_id=expense.id,
                approver_id=step_data["approver_id"],
                step_order=index + 1,
                is_required=True,
                is_active=(index == 0),
                source=ApprovalStepSource.HIERARCHY,
                commit=False
            )

        rule_start_order = len(hierarchy_steps) + 1
        rule_active = not hierarchy_steps
        for index, step_data in enumerate(rule_steps):
            is_active = False
            if rule_active:
                is_active = workflow_type != ApprovalType.SEQUENTIAL or index == 0

            self.approval_repo.create_step(
                expense_id=expense.id,
                approver_id=step_data["approver_id"],
                step_order=rule_start_order + index,
                is_required=step_data["is_required"],
                is_active=is_active,
                source=ApprovalStepSource.RULE,
                commit=False
            )

        self.db.commit()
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

        self.approval_repo.update_step(
            step,
            status=decision,
            remarks=remarks,
            decided_at=datetime.utcnow(),
            is_active=False,
            commit=False
        )

        expense = step.expense
        action = "APPROVED" if decision == StepStatus.APPROVED else "REJECTED"
        self.expense_repo.add_audit_log(expense.id, approver_id, action, remarks, commit=False)

        self._evaluate_workflow(expense)
        self.db.commit()

        updated_expense = self.expense_repo.get_by_id(expense.id)
        return {"message": f"Step {action.lower()}", "expense_status": updated_expense.status.value}

    def _build_approval_plan(self, employee_id, rule):
        hierarchy_chain = self.hierarchy_service.get_approval_chain(employee_id)
        seen = set()
        hierarchy_steps = []
        rule_steps = []

        for manager in hierarchy_chain:
            manager_key = str(manager.id)
            if manager_key in seen or not manager.is_active:
                continue
            seen.add(manager_key)
            hierarchy_steps.append({
                "approver_id": manager.id,
                "is_required": True
            })

        if rule and rule.approvers:
            for approver_config in sorted(rule.approvers, key=lambda a: a.step_order):
                approver_key = str(approver_config.approver_id)
                if approver_key in seen:
                    continue
                seen.add(approver_key)
                rule_steps.append({
                    "approver_id": approver_config.approver_id,
                    "is_required": approver_config.is_required
                })

        workflow_type = rule.approval_type if rule and rule.approvers else ApprovalType.SEQUENTIAL
        return workflow_type, hierarchy_steps, rule_steps

    def _evaluate_workflow(self, expense):
        steps = self.approval_repo.get_expense_steps(expense.id)
        if not steps:
            return

        hierarchy_steps = [s for s in steps if s.source == ApprovalStepSource.HIERARCHY]
        rule_steps = [s for s in steps if s.source == ApprovalStepSource.RULE]
        rule = self.approval_repo.get_active_rule(expense.company_id)

        if hierarchy_steps:
            if self._has_required_rejection(hierarchy_steps):
                self._reject_expense(expense, steps)
                return

            hierarchy_pending = [s for s in hierarchy_steps if s.status == StepStatus.PENDING]
            if hierarchy_pending:
                self._activate_next_sequential_step(hierarchy_steps)
                return

        if not rule_steps:
            self.expense_repo.update(expense, status=ExpenseStatus.APPROVED, commit=False)
            return

        if self._has_required_rejection(rule_steps):
            self._reject_expense(expense, steps)
            return

        workflow_type = rule.approval_type if rule else ApprovalType.SEQUENTIAL

        if workflow_type == ApprovalType.SEQUENTIAL:
            pending_count = sum(1 for s in rule_steps if s.status == StepStatus.PENDING)
            if pending_count > 0:
                self._activate_next_sequential_step(rule_steps)
                return

            self.expense_repo.update(
                expense,
                status=ExpenseStatus.REJECTED if any(s.status == StepStatus.REJECTED for s in rule_steps) else ExpenseStatus.APPROVED,
                commit=False
            )
            return

        if not any(s.is_active for s in rule_steps if s.status == StepStatus.PENDING):
            for step in rule_steps:
                if step.status == StepStatus.PENDING:
                    self.approval_repo.update_step(step, is_active=True, commit=False)

        total = len(rule_steps)
        approved_count = sum(1 for s in rule_steps if s.status == StepStatus.APPROVED)
        rejected_count = sum(1 for s in rule_steps if s.status == StepStatus.REJECTED)
        pending_count = sum(1 for s in rule_steps if s.status == StepStatus.PENDING)

        if workflow_type == ApprovalType.PARALLEL:
            if pending_count == 0:
                self.expense_repo.update(
                    expense,
                    status=ExpenseStatus.APPROVED if approved_count > 0 else ExpenseStatus.REJECTED,
                    commit=False
                )
            return

        threshold = (rule.approval_percentage or 50) / 100.0 if rule else 0.5
        if total and approved_count / total >= threshold:
            self.expense_repo.update(expense, status=ExpenseStatus.APPROVED, commit=False)
            self._skip_pending_steps(rule_steps)
        elif total and rejected_count / total > (1 - threshold):
            self.expense_repo.update(expense, status=ExpenseStatus.REJECTED, commit=False)
            self._skip_pending_steps(rule_steps)

    def _has_required_rejection(self, steps):
        return any(step.status == StepStatus.REJECTED and step.is_required for step in steps)

    def _activate_next_sequential_step(self, steps):
        active_pending = next((s for s in steps if s.status == StepStatus.PENDING and s.is_active), None)
        if active_pending:
            return

        next_pending = next((s for s in sorted(steps, key=lambda x: x.step_order) if s.status == StepStatus.PENDING), None)
        if next_pending:
            self.approval_repo.update_step(next_pending, is_active=True, commit=False)

    def _skip_pending_steps(self, steps):
        for step in steps:
            if step.status == StepStatus.PENDING:
                self.approval_repo.update_step(step, status=StepStatus.SKIPPED, is_active=False, commit=False)

    def _reject_expense(self, expense, steps):
        self.expense_repo.update(expense, status=ExpenseStatus.REJECTED, commit=False)
        self._skip_pending_steps(steps)

    def _format_rule(self, rule):
        return {
            "id": str(rule.id),
            "name": rule.name,
            "approval_type": rule.approval_type.value if hasattr(rule.approval_type, "value") else rule.approval_type,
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
