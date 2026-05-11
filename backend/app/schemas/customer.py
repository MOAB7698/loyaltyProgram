from pydantic import BaseModel
from typing import Optional

class CustomerCreate(BaseModel):
    name: str
    email: str
    phone: Optional[str] = None

class CustomerUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None

class Customer(BaseModel):
    id: int
    name: str
    email: str
    phone: Optional[str] = None
    loyalty_points: float
    total_spent: float

    class Config:
        orm_mode = True