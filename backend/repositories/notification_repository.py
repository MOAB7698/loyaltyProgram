from sqlalchemy.orm import Session
from models.notification import Notification
from typing import List

class NotificationRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self, skip: int = 0, limit: int = 100) -> List[Notification]:
        return self.db.query(Notification).offset(skip).limit(limit).all()

    def get_by_id(self, notification_id: int) -> Notification:
        return self.db.query(Notification).filter(Notification.id == notification_id).first()

    def create(self, notification: Notification) -> Notification:
        self.db.add(notification)
        self.db.commit()
        self.db.refresh(notification)
        return notification

    def update(self, notification: Notification) -> Notification:
        self.db.commit()
        self.db.refresh(notification)
        return notification

    def delete(self, notification: Notification) -> None:
        self.db.delete(notification)
        self.db.commit()