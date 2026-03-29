from typing import Optional, List
from uuid import UUID
from sqlalchemy.orm import Session, joinedload
from app.models.approval_rule import ApprovalRule, ApprovalRuleApprover
from app.models.approval_step import ApprovalStep, ApprovalStepSource, StepStatus


class ApprovalRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_rule(self, company_id: UUID, name: str, approval_type: str,
                    approval_percentage: Optional[int] = None) -> ApprovalRule:
        rule = ApprovalRule(
            company_id=company_id,
            name=name,
            approval_type=approval_type,
            approval_percentage=approval_percentage
        )
        self.db.add(rule)
        self.db.commit()
        self.db.refresh(rule)
        return rule

    def add_approver_to_rule(self, rule_id: UUID, approver_id: UUID,
                              step_order: int, is_required: bool = True) -> ApprovalRuleApprover:
        approver = ApprovalRuleApprover(
            rule_id=rule_id,
            approver_id=approver_id,
            step_order=step_order,
            is_required=is_required
        )
        self.db.add(approver)
        self.db.commit()
        return approver

    def get_rule_by_id(self, rule_id: UUID) -> Optional[ApprovalRule]:
        return self.db.query(ApprovalRule).options(
            joinedload(ApprovalRule.approvers)
        ).filter(ApprovalRule.id == rule_id).first()

    def get_active_rule(self, company_id: UUID) -> Optional[ApprovalRule]:
        return self.db.query(ApprovalRule).options(
            joinedload(ApprovalRule.approvers)
        ).filter(
            ApprovalRule.company_id == company_id,
            ApprovalRule.is_active == True
        ).first()

    def get_company_rules(self, company_id: UUID) -> List[ApprovalRule]:
        return self.db.query(ApprovalRule).options(
            joinedload(ApprovalRule.approvers)
        ).filter(ApprovalRule.company_id == company_id).order_by(ApprovalRule.created_at.desc()).all()

    def update_rule(self, rule: ApprovalRule, **kwargs) -> ApprovalRule:
        for key, value in kwargs.items():
            if hasattr(rule, key) and value is not None:
                setattr(rule, key, value)
        self.db.commit()
        self.db.refresh(rule)
        return rule

    def delete_rule_approvers(self, rule_id: UUID):
        self.db.query(ApprovalRuleApprover).filter(ApprovalRuleApprover.rule_id == rule_id).delete()
        self.db.commit()

    def delete_rule(self, rule_id: UUID):
        self.delete_rule_approvers(rule_id)
        self.db.query(ApprovalRule).filter(ApprovalRule.id == rule_id).delete()
        self.db.commit()

    # === Approval Steps (per-expense) ===

    def create_step(self, expense_id: UUID, approver_id: UUID, step_order: int,
                    is_required: bool = True, is_active: bool = False,
                    source: ApprovalStepSource = ApprovalStepSource.RULE,
                    commit: bool = True) -> ApprovalStep:
        step = ApprovalStep(
            expense_id=expense_id,
            approver_id=approver_id,
            step_order=step_order,
            source=source,
            is_required=is_required,
            is_active=is_active
        )
        self.db.add(step)
        if commit:
            self.db.commit()
            self.db.refresh(step)
        else:
            self.db.flush()
        return step

    def get_step_by_id(self, step_id: UUID) -> Optional[ApprovalStep]:
        return self.db.query(ApprovalStep).options(
            joinedload(ApprovalStep.expense),
            joinedload(ApprovalStep.approver)
        ).filter(ApprovalStep.id == step_id).first()

    def get_pending_steps_for_approver(self, approver_id: UUID) -> List[ApprovalStep]:
        return self.db.query(ApprovalStep).options(
            joinedload(ApprovalStep.expense),
            joinedload(ApprovalStep.approver)
        ).filter(
            ApprovalStep.approver_id == approver_id,
            ApprovalStep.status == StepStatus.PENDING,
            ApprovalStep.is_active == True
        ).order_by(ApprovalStep.created_at.desc()).all()

    def get_expense_steps(self, expense_id: UUID) -> List[ApprovalStep]:
        return self.db.query(ApprovalStep).options(
            joinedload(ApprovalStep.approver)
        ).filter(
            ApprovalStep.expense_id == expense_id
        ).order_by(ApprovalStep.step_order).all()

    def update_step(self, step: ApprovalStep, commit: bool = True, **kwargs) -> ApprovalStep:
        for key, value in kwargs.items():
            if hasattr(step, key):
                setattr(step, key, value)
        if commit:
            self.db.commit()
            self.db.refresh(step)
        else:
            self.db.flush()
        return step
