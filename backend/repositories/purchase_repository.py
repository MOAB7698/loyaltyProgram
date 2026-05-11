from sqlalchemy.orm import Session
from models.purchase import Purchase
from typing import List

class PurchaseRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self, skip: int = 0, limit: int = 100) -> List[Purchase]:
        return self.db.query(Purchase).offset(skip).limit(limit).all()

    def get_by_id(self, purchase_id: int) -> Purchase:
        return self.db.query(Purchase).filter(Purchase.id == purchase_id).first()

    def create(self, purchase: Purchase) -> Purchase:
        self.db.add(purchase)
        self.db.commit()
        self.db.refresh(purchase)
        return purchase

    def update(self, purchase: Purchase) -> Purchase:
        self.db.commit()
        self.db.refresh(purchase)
        return purchase

    def delete(self, purchase: Purchase) -> None:
        self.db.delete(purchase)
        self.db.commit()