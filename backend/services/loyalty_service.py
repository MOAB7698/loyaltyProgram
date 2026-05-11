from sqlalchemy.orm import Session
from models.rule import Rule
from schemas.rule_schemas import RuleCreate, RuleUpdate
from typing import List

def get_rules(db: Session) -> List[Rule]:
    return db.query(Rule).filter(Rule.is_active == True).all()

def get_rule_by_id(db: Session, rule_id: int) -> Rule:
    return db.query(Rule).filter(Rule.id == rule_id).first()

def create_rule(db: Session, rule: RuleCreate) -> Rule:
    db_rule = Rule(**rule.dict())
    db.add(db_rule)
    db.commit()
    db.refresh(db_rule)
    return db_rule

def update_rule(db: Session, rule_id: int, rule_update: RuleUpdate) -> Rule:
    db_rule = get_rule_by_id(db, rule_id)
    if db_rule:
        for key, value in rule_update.dict(exclude_unset=True).items():
            setattr(db_rule, key, value)
        db.commit()
        db.refresh(db_rule)
    return db_rule

def delete_rule(db: Session, rule_id: int) -> bool:
    db_rule = get_rule_by_id(db, rule_id)
    if db_rule:
        db.delete(db_rule)
        db.commit()
        return True
    return False

def calculate_points(db: Session, amount: float) -> int:
    rules = get_rules(db)
    total_points = 0
    for rule in rules:
        condition = rule.condition
        if "amount" in condition:
            op = condition.get("op", ">")
            threshold = condition["amount"]
            if op == ">" and amount > threshold:
                total_points += rule.points
            elif op == ">=" and amount >= threshold:
                total_points += rule.points
            # Add more conditions as needed
    return total_points