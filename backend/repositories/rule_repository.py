from sqlalchemy.orm import Session
from models.rule import Rule
from typing import List

class RuleRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all_active(self) -> List[Rule]:
        return self.db.query(Rule).filter(Rule.is_active == True).all()

    def get_by_id(self, rule_id: int) -> Rule:
        return self.db.query(Rule).filter(Rule.id == rule_id).first()

    def create(self, rule: Rule) -> Rule:
        self.db.add(rule)
        self.db.commit()
        self.db.refresh(rule)
        return rule

    def update(self, rule: Rule) -> Rule:
        self.db.commit()
        self.db.refresh(rule)
        return rule

    def delete(self, rule: Rule) -> None:
        self.db.delete(rule)
        self.db.commit()