from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database.database import get_db
from services.rule_service import *
from schemas.rule_schemas import *
from .dependencies import get_current_active_user, check_permission
from typing import List

router = APIRouter(prefix="/rules", tags=["rules"])

@router.get("/", response_model=List[Rule])
def read_rules(db: Session = Depends(get_db), current_user = Depends(check_permission("manage_rules"))):
    rules = get_rules(db)
    return rules

@router.get("/{rule_id}", response_model=Rule)
def read_rule(rule_id: int, db: Session = Depends(get_db), current_user = Depends(check_permission("manage_rules"))):
    db_rule = get_rule_by_id(db, rule_id)
    if db_rule is None:
        raise HTTPException(status_code=404, detail="Rule not found")
    return db_rule

@router.post("/", response_model=Rule)
def create_rule_endpoint(rule: RuleCreate, db: Session = Depends(get_db), current_user = Depends(check_permission("manage_rules"))):
    return create_rule(db, rule)

@router.put("/{rule_id}", response_model=Rule)
def update_rule_endpoint(rule_id: int, rule: RuleUpdate, db: Session = Depends(get_db), current_user = Depends(check_permission("manage_rules"))):
    db_rule = update_rule(db, rule_id, rule)
    if db_rule is None:
        raise HTTPException(status_code=404, detail="Rule not found")
    return db_rule

@router.delete("/{rule_id}")
def delete_rule_endpoint(rule_id: int, db: Session = Depends(get_db), current_user = Depends(check_permission("manage_rules"))):
    success = delete_rule(db, rule_id)
    if not success:
        raise HTTPException(status_code=404, detail="Rule not found")
    return {"message": "Rule deleted"}