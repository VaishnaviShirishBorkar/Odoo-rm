import uuid
import enum
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Integer, Text, Enum, ForeignKey, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base


class StepStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    SKIPPED = "skipped"


class ApprovalStepSource(str, enum.Enum):
    HIERARCHY = "hierarchy"
    RULE = "rule"


class ApprovalStep(Base):
    """Tracks individual approver decisions for a specific expense."""
    __tablename__ = "approval_steps"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    expense_id = Column(UUID(as_uuid=True), ForeignKey("expenses.id"), nullable=False)
    approver_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    step_order = Column(Integer, nullable=False, default=0)
    source = Column(String(20), nullable=False, default=ApprovalStepSource.RULE.value)
    is_required = Column(Boolean, default=True)
    status = Column(Enum(StepStatus), default=StepStatus.PENDING, nullable=False)
    is_active = Column(Boolean, default=False)
    remarks = Column(Text, nullable=True)
    decided_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    expense = relationship("Expense", back_populates="approval_steps")
    approver = relationship("User", back_populates="approval_steps", foreign_keys=[approver_id])
