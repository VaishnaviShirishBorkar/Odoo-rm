from typing import Optional, List
from uuid import UUID
from sqlalchemy.orm import Session
from app.models.company import Company


class CompanyRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, name: str, base_currency: str) -> Company:
        company = Company(name=name, base_currency=base_currency.upper())
        self.db.add(company)
        self.db.commit()
        self.db.refresh(company)
        return company

    def get_by_id(self, company_id: UUID) -> Optional[Company]:
        return self.db.query(Company).filter(Company.id == company_id).first()

    def get_all(self) -> List[Company]:
        return self.db.query(Company).filter(Company.is_active == True).all()
