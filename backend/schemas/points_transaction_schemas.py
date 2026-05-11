from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class PointsTransactionBase(BaseModel):
    customer_id: int
    points: int
    reason: str

class PointsTransactionCreate(PointsTransactionBase):
    pass

class PointsTransactionUpdate(BaseModel):
    points: Optional[int] = None
    reason: Optional[str] = None

class PointsTransaction(PointsTransactionBase):
    id: int
    created_at: datetime

    class Config:
        orm_mode = True