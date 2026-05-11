from sqlalchemy.orm import Session
from models.points_transaction import PointsTransaction
from typing import List

class PointsTransactionRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self, customer_id: int = None, skip: int = 0, limit: int = 100) -> List[PointsTransaction]:
        query = self.db.query(PointsTransaction)
        if customer_id:
            query = query.filter(PointsTransaction.customer_id == customer_id)
        return query.offset(skip).limit(limit).all()

    def get_by_id(self, transaction_id: int) -> PointsTransaction:
        return self.db.query(PointsTransaction).filter(PointsTransaction.id == transaction_id).first()

    def create(self, transaction: PointsTransaction) -> PointsTransaction:
        self.db.add(transaction)
        self.db.commit()
        self.db.refresh(transaction)
        return transaction

    def update(self, transaction: PointsTransaction) -> PointsTransaction:
        self.db.commit()
        self.db.refresh(transaction)
        return transaction

    def delete(self, transaction: PointsTransaction) -> None:
        self.db.delete(transaction)
        self.db.commit()