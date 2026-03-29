import uuid
import enum
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Date, Numeric, Text, Enum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base


class ExpenseStatus(str, enum.Enum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class Expense(Base):
    __tablename__ = "expenses"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id"), nullable=False)
    employee_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    expense_date = Column(Date, nullable=False)
    category = Column(String(100), nullable=False)
    paid_by = Column(String(50), nullable=False, default="cash")
    amount = Column(Numeric(12, 2), nullable=False)
    currency = Column(String(3), nullable=False, default="INR")
    converted_amount = Column(Numeric(12, 2), nullable=True)
    conversion_rate = Column(Numeric(12, 6), nullable=True)
    receipt_url = Column(String(500), nullable=True)
    status = Column(Enum(ExpenseStatus), default=ExpenseStatus.DRAFT, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    company = relationship("Company", back_populates="expenses")
    employee = relationship("User", back_populates="expenses", foreign_keys=[employee_id])
    approval_steps = relationship("ApprovalStep", back_populates="expense", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="expense", cascade="all, delete-orphan", order_by="AuditLog.created_at")
