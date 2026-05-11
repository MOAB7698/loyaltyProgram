from sqlalchemy.orm import Session
from sqlalchemy import func
from models.customer import Customer
from models.purchase import Purchase
from models.points_transaction import PointsTransaction
from typing import Dict

def get_dashboard_stats(db: Session) -> Dict:
    total_customers = db.query(func.count(Customer.id)).scalar()
    total_purchases = db.query(func.count(Purchase.id)).scalar()
    total_points_issued = db.query(func.sum(PointsTransaction.points)).filter(PointsTransaction.points > 0).scalar() or 0
    total_points_redeemed = abs(db.query(func.sum(PointsTransaction.points)).filter(PointsTransaction.points < 0).scalar() or 0)

    return {
        "total_customers": total_customers,
        "total_purchases": total_purchases,
        "total_points_issued": total_points_issued,
        "total_points_redeemed": total_points_redeemed
    }