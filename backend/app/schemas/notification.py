from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class NotificationCreate(BaseModel):
    user_id: Optional[int] = None
    customer_id: Optional[int] = None
    type: str
    message: str

class Notification(BaseModel):
    id: int
    user_id: Optional[int] = None
    customer_id: Optional[int] = None
    type: str
    message: str
    status: str

    class Config:
        orm_mode = True