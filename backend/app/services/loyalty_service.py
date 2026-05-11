from sqlalchemy.orm import Session
from app.models import LoyaltyRule, LoyaltyTransaction

class LoyaltyService:
    @staticmethod
    def calculate_points(db: Session, amount: float, tenant_id: int):
        rules = db.query(LoyaltyRule).filter(LoyaltyRule.tenant_id == tenant_id, LoyaltyRule.is_active == True).all()
        points = 0.0
        for rule in rules:
            if rule.rule_type == 'purchase' and eval(rule.condition.replace('amount', str(amount))):
                points += rule.points
        return points

    @staticmethod
    def create_loyalty_transaction(db: Session, customer_id: int, type: str, points: float, description: str):
        transaction = LoyaltyTransaction(
            customer_id=customer_id,
            type=type,
            points=points,
            description=description
        )
        db.add(transaction)
        db.commit()
        db.refresh(transaction)
        return transaction