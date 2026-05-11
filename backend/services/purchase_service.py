from sqlalchemy.orm import Session
from models.purchase import Purchase
from models.customer import Customer
from models.points_transaction import PointsTransaction
from schemas.purchase_schemas import PurchaseCreate, PurchaseUpdate
from services.loyalty_service import calculate_points
from typing import List

def get_purchases(db: Session, skip: int = 0, limit: int = 100) -> List[Purchase]:
    return db.query(Purchase).offset(skip).limit(limit).all()

def get_purchase_by_id(db: Session, purchase_id: int) -> Purchase:
    return db.query(Purchase).filter(Purchase.id == purchase_id).first()

def create_purchase(db: Session, purchase: PurchaseCreate) -> Purchase:
    points_earned = calculate_points(db, purchase.amount)
    db_purchase = Purchase(
        customer_id=purchase.customer_id,
        amount=purchase.amount,
        points_earned=points_earned
    )
    db.add(db_purchase)
    db.commit()
    db.refresh(db_purchase)

    # Update customer points
    customer = db.query(Customer).filter(Customer.id == purchase.customer_id).first()
    customer.points_balance += points_earned
    db.commit()

    # Create points transaction
    db_transaction = PointsTransaction(
        customer_id=purchase.customer_id,
        points=points_earned,
        reason=f"Purchase of {purchase.amount}"
    )
    db.add(db_transaction)
    db.commit()

    return db_purchase

def update_purchase(db: Session, purchase_id: int, purchase_update: PurchaseUpdate) -> Purchase:
    db_purchase = get_purchase_by_id(db, purchase_id)
    if db_purchase:
        old_amount = db_purchase.amount
        for key, value in purchase_update.dict(exclude_unset=True).items():
            setattr(db_purchase, key, value)
        new_points = calculate_points(db, db_purchase.amount)
        points_diff = new_points - db_purchase.points_earned
        db_purchase.points_earned = new_points
        db.commit()
        db.refresh(db_purchase)

        # Update customer points
        customer = db.query(Customer).filter(Customer.id == db_purchase.customer_id).first()
        customer.points_balance += points_diff
        db.commit()

        # Update transaction
        transaction = db.query(PointsTransaction).filter(
            PointsTransaction.customer_id == db_purchase.customer_id,
            PointsTransaction.reason.like(f"Purchase of {old_amount}")
        ).first()
        if transaction:
            transaction.points = new_points
            transaction.reason = f"Purchase of {db_purchase.amount}"
            db.commit()

    return db_purchase

def delete_purchase(db: Session, purchase_id: int) -> bool:
    db_purchase = get_purchase_by_id(db, purchase_id)
    if db_purchase:
        # Revert points
        customer = db.query(Customer).filter(Customer.id == db_purchase.customer_id).first()
        customer.points_balance -= db_purchase.points_earned
        db.commit()

        # Delete transaction
        transaction = db.query(PointsTransaction).filter(
            PointsTransaction.customer_id == db_purchase.customer_id,
            PointsTransaction.reason.like(f"Purchase of {db_purchase.amount}")
        ).first()
        if transaction:
            db.delete(transaction)

        db.delete(db_purchase)
        db.commit()
        return True
    return False