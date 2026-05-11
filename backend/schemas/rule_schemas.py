from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime

class RuleBase(BaseModel):
    name: str
    condition: dict[str, Any]
    points: int

class RuleCreate(RuleBase):
    pass

class RuleUpdate(BaseModel):
    name: Optional[str] = None
    condition: Optional[dict[str, Any]] = None
    points: Optional[int] = None
    is_active: Optional[bool] = None

class Rule(RuleBase):
    id: int
    is_active: bool
    created_at: datetime

    class Config:
        orm_mode = True