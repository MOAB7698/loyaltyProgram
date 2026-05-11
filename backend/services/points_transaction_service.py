from sqlalchemy.orm import Session
from models.points_transaction import PointsTransaction
from schemas.points_transaction_schemas import PointsTransactionCreate, PointsTransactionUpdate
from models.customer import Customer
from typing import List

def get_points_transactions(db: Session, customer_id: int = None, skip: int = 0, limit: int = 100) -> List[PointsTransaction]:
    query = db.query(PointsTransaction)
    if customer_id:
        query = query.filter(PointsTransaction.customer_id == customer_id)
    return query.offset(skip).limit(limit).all()

def get_points_transaction_by_id(db: Session, transaction_id: int) -> PointsTransaction:
    return db.query(PointsTransaction).filter(PointsTransaction.id == transaction_id).first()

def create_points_transaction(db: Session, transaction: PointsTransactionCreate) -> PointsTransaction:
    db_transaction = PointsTransaction(**transaction.dict())
    db.add(db_transaction)
    db.commit()
    db.refresh(db_transaction)

    # Update customer balance
    customer = db.query(Customer).filter(Customer.id == transaction.customer_id).first()
    customer.points_balance += transaction.points
    db.commit()

    return db_transaction

def update_points_transaction(db: Session, transaction_id: int, transaction_update: PointsTransactionUpdate) -> PointsTransaction:
    db_transaction = get_points_transaction_by_id(db, transaction_id)
    if db_transaction:
        old_points = db_transaction.points
        for key, value in transaction_update.dict(exclude_unset=True).items():
            setattr(db_transaction, key, value)
        points_diff = db_transaction.points - old_points
        db.commit()
        db.refresh(db_transaction)

        # Update customer balance
        customer = db.query(Customer).filter(Customer.id == db_transaction.customer_id).first()
        customer.points_balance += points_diff
        db.commit()

    return db_transaction

def delete_points_transaction(db: Session, transaction_id: int) -> bool:
    db_transaction = get_points_transaction_by_id(db, transaction_id)
    if db_transaction:
        # Revert balance
        customer = db.query(Customer).filter(Customer.id == db_transaction.customer_id).first()
        customer.points_balance -= db_transaction.points
        db.commit()

        db.delete(db_transaction)
        db.commit()
        return True
    return False