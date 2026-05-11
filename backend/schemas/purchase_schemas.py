from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class PurchaseBase(BaseModel):
    customer_id: int
    amount: float

class PurchaseCreate(PurchaseBase):
    pass

class PurchaseUpdate(BaseModel):
    amount: Optional[float] = None

class Purchase(PurchaseBase):
    id: int
    points_earned: int
    created_at: datetime

    class Config:
        orm_mode = True