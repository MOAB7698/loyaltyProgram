from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class PurchaseCreate(BaseModel):
    customer_id: int
    amount: float
    description: Optional[str] = None

class Purchase(BaseModel):
    id: int
    customer_id: int
    amount: float
    points_earned: float
    description: Optional[str] = None
    purchase_date: datetime

    class Config:
        orm_mode = True