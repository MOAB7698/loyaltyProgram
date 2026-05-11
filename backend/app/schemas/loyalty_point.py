from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime


class LoyaltyRuleBase(BaseModel):
    name: str
    description: Optional[str] = None
    condition: Dict[str, Any]
    points_per_unit: float = 1.0


class LoyaltyRuleCreate(LoyaltyRuleBase):
    pass


class LoyaltyRuleUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    condition: Optional[Dict[str, Any]] = None
    points_per_unit: Optional[float] = None
    is_active: Optional[bool] = None


class LoyaltyRule(LoyaltyRuleBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True


class LoyaltyTransactionBase(BaseModel):
    customer_id: int
    points: float
    transaction_type: str
    description: Optional[str] = None


class LoyaltyTransactionCreate(LoyaltyTransactionBase):
    rule_id: Optional[int] = None


class LoyaltyTransaction(LoyaltyTransactionBase):
    id: int
    transaction_date: datetime
    rule_id: Optional[int]

    class Config:
        from_attributes = True