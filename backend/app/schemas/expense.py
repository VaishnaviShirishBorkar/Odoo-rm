from pydantic import BaseModel
from typing import Optional, List
from datetime import date


class CreateExpenseRequest(BaseModel):
    title: str
    description: Optional[str] = None
    expense_date: date
    category: str
    paid_by: str = "cash"
    amount: float
    currency: str = "INR"


class UpdateExpenseRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    expense_date: Optional[date] = None
    category: Optional[str] = None
    paid_by: Optional[str] = None
    amount: Optional[float] = None
    currency: Optional[str] = None


class AuditLogResponse(BaseModel):
    id: str
    actor_name: str
    action: str
    details: Optional[str] = None
    created_at: str

    class Config:
        from_attributes = True


class ApprovalStepResponse(BaseModel):
    id: str
    approver_name: str
    approver_email: str
    step_order: int
    is_required: bool
    status: str
    remarks: Optional[str] = None
    decided_at: Optional[str] = None

    class Config:
        from_attributes = True


class ExpenseResponse(BaseModel):
    id: str
    employee_name: str
    employee_email: str
    title: str
    description: Optional[str] = None
    expense_date: str
    category: str
    paid_by: str
    amount: float
    currency: str
    converted_amount: Optional[float] = None
    conversion_rate: Optional[float] = None
    receipt_url: Optional[str] = None
    status: str
    created_at: str
    updated_at: str
    approval_steps: List[ApprovalStepResponse] = []
    audit_logs: List[AuditLogResponse] = []

    class Config:
        from_attributes = True


class ExpenseListResponse(BaseModel):
    id: str
    employee_name: str
    title: str
    expense_date: str
    category: str
    paid_by: str
    amount: float
    currency: str
    converted_amount: Optional[float] = None
    status: str
    created_at: str

    class Config:
        from_attributes = True


class ExpenseSummary(BaseModel):
    draft_count: int = 0
    draft_total: float = 0.0
    submitted_count: int = 0
    submitted_total: float = 0.0
    pending_count: int = 0
    pending_total: float = 0.0
    approved_count: int = 0
    approved_total: float = 0.0
    rejected_count: int = 0
    rejected_total: float = 0.0
