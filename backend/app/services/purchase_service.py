from sqlalchemy.orm import Session
from app.models import Purchase, Customer
from app.services.loyalty_service import LoyaltyService

class PurchaseService:
    @staticmethod
    def create_purchase(db: Session, purchase_data):
        customer = db.query(Customer).filter(Customer.id == purchase_data.customer_id).first()
        if not customer:
            raise ValueError("Customer not found")

        points_earned = LoyaltyService.calculate_points(db, purchase_data.amount, customer.tenant_id)

        db_purchase = Purchase(
            customer_id=purchase_data.customer_id,
            amount=purchase_data.amount,
            points_earned=points_earned,
            description=purchase_data.description
        )
        db.add(db_purchase)

        # Update customer totals
        customer.loyalty_points += points_earned
        customer.total_spent += purchase_data.amount

        db.commit()
        db.refresh(db_purchase)
        return db_purchase

    @staticmethod
    def get_purchases_by_customer(db: Session, customer_id: int):
        return db.query(Purchase).filter(Purchase.customer_id == customer_id).all()