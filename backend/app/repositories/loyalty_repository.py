from sqlalchemy.orm import Session
from typing import List, Optional
from ..models.loyalty_point import LoyaltyRule, LoyaltyTransaction
from ..schemas.loyalty_point import LoyaltyRuleCreate, LoyaltyRuleUpdate, LoyaltyTransactionCreate


class LoyaltyRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_rule(self, rule_id: int) -> Optional[LoyaltyRule]:
        return self.db.query(LoyaltyRule).filter(LoyaltyRule.id == rule_id).first()

    def get_rules(self, skip: int = 0, limit: int = 100) -> List[LoyaltyRule]:
        return self.db.query(LoyaltyRule).offset(skip).limit(limit).all()

    def get_active_rules(self) -> List[LoyaltyRule]:
        return self.db.query(LoyaltyRule).filter(LoyaltyRule.is_active == True).all()

    def create_rule(self, rule: LoyaltyRuleCreate) -> LoyaltyRule:
        db_rule = LoyaltyRule(**rule.dict())
        self.db.add(db_rule)
        self.db.commit()
        self.db.refresh(db_rule)
        return db_rule

    def update_rule(self, rule_id: int, rule_update: LoyaltyRuleUpdate) -> Optional[LoyaltyRule]:
        db_rule = self.get_rule(rule_id)
        if db_rule:
            for key, value in rule_update.dict(exclude_unset=True).items():
                setattr(db_rule, key, value)
            self.db.commit()
            self.db.refresh(db_rule)
        return db_rule

    def delete_rule(self, rule_id: int) -> bool:
        db_rule = self.get_rule(rule_id)
        if db_rule:
            self.db.delete(db_rule)
            self.db.commit()
            return True
        return False

    def get_transaction(self, transaction_id: int) -> Optional[LoyaltyTransaction]:
        return self.db.query(LoyaltyTransaction).filter(LoyaltyTransaction.id == transaction_id).first()

    def get_transactions_by_customer(self, customer_id: int, skip: int = 0, limit: int = 100) -> List[LoyaltyTransaction]:
        return self.db.query(LoyaltyTransaction).filter(LoyaltyTransaction.customer_id == customer_id).offset(skip).limit(limit).all()

    def create_transaction(self, transaction: LoyaltyTransactionCreate) -> LoyaltyTransaction:
        db_transaction = LoyaltyTransaction(**transaction.dict())
        self.db.add(db_transaction)
        self.db.commit()
        self.db.refresh(db_transaction)
        return db_transaction