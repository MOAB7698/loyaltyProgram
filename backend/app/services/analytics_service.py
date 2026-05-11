from sqlalchemy.orm import Session
from sqlalchemy import func
from ..repositories.customer_repository import CustomerRepository
from ..repositories.purchase_repository import PurchaseRepository
from ..repositories.loyalty_repository import LoyaltyRepository


class AnalyticsService:
    def __init__(self, db: Session):
        self.db = db
        self.customer_repo = CustomerRepository(db)
        self.purchase_repo = PurchaseRepository(db)
        self.loyalty_repo = LoyaltyRepository(db)

    def get_total_customers(self):
        return self.db.query(func.count(Customer.id)).scalar()

    def get_total_purchases(self):
        return self.db.query(func.count(Purchase.id)).scalar()

    def get_total_revenue(self):
        return self.db.query(func.sum(Purchase.amount)).scalar() or 0

    def get_total_loyalty_points(self):
        return self.db.query(func.sum(Customer.loyalty_points)).scalar() or 0

    def get_recent_purchases(self, limit: int = 10):
        return self.purchase_repo.get_purchases(limit=limit)

    def get_top_customers_by_points(self, limit: int = 10):
        return self.db.query(Customer).order_by(Customer.loyalty_points.desc()).limit(limit).all()

    def get_dashboard_stats(self):
        return {
            "total_customers": self.get_total_customers(),
            "total_purchases": self.get_total_purchases(),
            "total_revenue": self.get_total_revenue(),
            "total_loyalty_points": self.get_total_loyalty_points(),
            "recent_purchases": [p.__dict__ for p in self.get_recent_purchases()],
            "top_customers": [c.__dict__ for c in self.get_top_customers_by_points()]
        }