from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class NotificationBase(BaseModel):
    customer_id: int
    type: str
    message: str

class NotificationCreate(NotificationBase):
    pass

class NotificationUpdate(BaseModel):
    sent: Optional[bool] = None

class Notification(NotificationBase):
    id: int
    sent: bool
    created_at: datetime

    class Config:
        orm_mode = True