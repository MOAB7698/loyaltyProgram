from sqlalchemy.orm import Session
from app.models import Purchase

class PurchaseRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_purchases_by_customer(self, customer_id: int):
        return self.db.query(Purchase).filter(Purchase.customer_id == customer_id).all()

    def create_purchase(self, purchase: Purchase):
        self.db.add(purchase)
        self.db.commit()
        self.db.refresh(purchase)
        return purchase