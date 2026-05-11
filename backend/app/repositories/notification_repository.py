from sqlalchemy.orm import Session
from typing import List, Optional
from ..models.notification import Notification
from ..schemas.notification import NotificationCreate, NotificationUpdate


class NotificationRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_notification(self, notification_id: int) -> Optional[Notification]:
        return self.db.query(Notification).filter(Notification.id == notification_id).first()

    def get_notifications(self, skip: int = 0, limit: int = 100) -> List[Notification]:
        return self.db.query(Notification).offset(skip).limit(limit).all()

    def get_pending_notifications(self) -> List[Notification]:
        return self.db.query(Notification).filter(Notification.status == "pending").all()

    def create_notification(self, notification: NotificationCreate) -> Notification:
        db_notification = Notification(**notification.dict())
        self.db.add(db_notification)
        self.db.commit()
        self.db.refresh(db_notification)
        return db_notification

    def update_notification(self, notification_id: int, notification_update: NotificationUpdate) -> Optional[Notification]:
        db_notification = self.get_notification(notification_id)
        if db_notification:
            for key, value in notification_update.dict(exclude_unset=True).items():
                setattr(db_notification, key, value)
            self.db.commit()
            self.db.refresh(db_notification)
        return db_notification

    def delete_notification(self, notification_id: int) -> bool:
        db_notification = self.get_notification(notification_id)
        if db_notification:
            self.db.delete(db_notification)
            self.db.commit()
            return True
        return False