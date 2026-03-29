import uuid
import enum
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Boolean, Integer, Enum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base


class ApprovalType(str, enum.Enum):
    SEQUENTIAL = "sequential"
    PARALLEL = "parallel"
    PERCENTAGE = "percentage"


class ApprovalRule(Base):
    __tablename__ = "approval_rules"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id"), nullable=False)
    name = Column(String(255), nullable=False)
    approval_type = Column(Enum(ApprovalType), nullable=False, default=ApprovalType.SEQUENTIAL)
    approval_percentage = Column(Integer, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    company = relationship("Company", back_populates="approval_rules")
    approvers = relationship("ApprovalRuleApprover", back_populates="rule", cascade="all, delete-orphan",
                             order_by="ApprovalRuleApprover.step_order")


class ApprovalRuleApprover(Base):
    """Defines which approvers are part of a rule template."""
    __tablename__ = "approval_rule_approvers"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    rule_id = Column(UUID(as_uuid=True), ForeignKey("approval_rules.id"), nullable=False)
    approver_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    step_order = Column(Integer, nullable=False, default=0)
    is_required = Column(Boolean, default=True)

    rule = relationship("ApprovalRule", back_populates="approvers")
    approver = relationship("User")
