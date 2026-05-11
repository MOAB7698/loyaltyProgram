from pydantic import BaseModel
from typing import Optional

class LoyaltyRuleCreate(BaseModel):
    rule_type: str
    condition: str
    points: float

class LoyaltyRule(BaseModel):
    id: int
    rule_type: str
    condition: str
    points: float
    is_active: bool

    class Config:
        orm_mode = True