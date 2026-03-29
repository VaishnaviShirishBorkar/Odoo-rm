from typing import Optional
from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.expense import CreateExpenseRequest, UpdateExpenseRequest
from app.services.expense_service import ExpenseService
from app.services.approval_service import ApprovalService
from app.dependencies import get_current_user

router = APIRouter(prefix="/api/expenses", tags=["Expenses"])


@router.get("")
def list_expenses(status: Optional[str] = None, db: Session = Depends(get_db),
                  current_user=Depends(get_current_user)):
    service = ExpenseService(db)
    return service.list_expenses(current_user.id, status)


@router.get("/summary")
def get_summary(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    service = ExpenseService(db)
    return service.get_summary(current_user.id)


@router.get("/{expense_id}")
def get_expense(expense_id: str, db: Session = Depends(get_db),
                current_user=Depends(get_current_user)):
    service = ExpenseService(db)
    return service.get_expense(expense_id, current_user)


@router.post("")
def create_expense(data: CreateExpenseRequest, db: Session = Depends(get_db),
                   current_user=Depends(get_current_user)):
    service = ExpenseService(db)
    return service.create_expense(current_user.id, current_user.company_id, data.model_dump())


@router.put("/{expense_id}")
def update_expense(expense_id: str, data: UpdateExpenseRequest, db: Session = Depends(get_db),
                   current_user=Depends(get_current_user)):
    service = ExpenseService(db)
    return service.update_expense(expense_id, current_user.id, data.model_dump(exclude_unset=True))


@router.post("/{expense_id}/submit")
def submit_expense(expense_id: str, db: Session = Depends(get_db),
                   current_user=Depends(get_current_user)):
    service = ApprovalService(db)
    return service.submit_expense(expense_id, current_user.id, current_user.company_id)


@router.post("/{expense_id}/receipt")
async def upload_receipt(expense_id: str, file: UploadFile = File(...),
                         db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    service = ExpenseService(db)
    return await service.upload_receipt(expense_id, current_user.id, file)
