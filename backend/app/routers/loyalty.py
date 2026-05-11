from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.models import LoyaltyRule
from app.schemas import LoyaltyRuleCreate, LoyaltyRule
from app.core import get_db
from app.core.dependencies import get_current_active_user

router = APIRouter()

@router.post("/rules", response_model=LoyaltyRule)
def create_loyalty_rule(rule: LoyaltyRuleCreate, db: Session = Depends(get_db), current_user = Depends(get_current_active_user)):
    db_rule = LoyaltyRule(
        tenant_id=current_user.tenant_id,
        rule_type=rule.rule_type,
        condition=rule.condition,
        points=rule.points
    )
    db.add(db_rule)
    db.commit()
    db.refresh(db_rule)
    return db_rule

@router.get("/rules", response_model=list[LoyaltyRule])
def get_loyalty_rules(db: Session = Depends(get_db), current_user = Depends(get_current_active_user)):
    return db.query(LoyaltyRule).filter(LoyaltyRule.tenant_id == current_user.tenant_id).all()