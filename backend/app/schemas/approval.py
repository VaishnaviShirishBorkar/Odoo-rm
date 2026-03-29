from pydantic import BaseModel
from typing import Optional, List


class ApproverConfig(BaseModel):
    approver_id: str
    step_order: int = 0
    is_required: bool = True


class CreateApprovalRuleRequest(BaseModel):
    name: str
    approval_type: str = "sequential"
    approval_percentage: Optional[int] = None
    approvers: List[ApproverConfig]


class UpdateApprovalRuleRequest(BaseModel):
    name: Optional[str] = None
    approval_type: Optional[str] = None
    approval_percentage: Optional[int] = None
    is_active: Optional[bool] = None
    approvers: Optional[List[ApproverConfig]] = None


class ApproverResponse(BaseModel):
    id: str
    approver_id: str
    approver_name: str
    approver_email: str
    step_order: int
    is_required: bool

    class Config:
        from_attributes = True


class ApprovalRuleResponse(BaseModel):
    id: str
    name: str
    approval_type: str
    approval_percentage: Optional[int] = None
    is_active: bool
    approvers: List[ApproverResponse] = []
    created_at: str

    class Config:
        from_attributes = True


class ApproveRejectRequest(BaseModel):
    remarks: Optional[str] = None


class PendingApprovalResponse(BaseModel):
    step_id: str
    expense_id: str
    title: str
    employee_name: str
    employee_email: str
    category: str
    amount: float
    currency: str
    converted_amount: Optional[float] = None
    expense_date: str
    status: str
    submitted_at: str

    class Config:
        from_attributes = True
