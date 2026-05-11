from sqlalchemy.orm import Session
from models.notification import Notification
from schemas.notification_schemas import NotificationCreate, NotificationUpdate
from models.customer import Customer
from tasks import send_email_notification
from typing import List

def get_notifications(db: Session, skip: int = 0, limit: int = 100) -> List[Notification]:
    return db.query(Notification).offset(skip).limit(limit).all()

def get_notification_by_id(db: Session, notification_id: int) -> Notification:
    return db.query(Notification).filter(Notification.id == notification_id).first()

def create_notification(db: Session, notification: NotificationCreate) -> Notification:
    db_notification = Notification(**notification.dict())
    db.add(db_notification)
    db.commit()
    db.refresh(db_notification)

    # Send notification asynchronously
    customer = db.query(Customer).filter(Customer.id == notification.customer_id).first()
    if customer and notification.type == "email":
        send_email_notification.delay(customer.email, "Loyalty Notification", notification.message)

    return db_notification

def update_notification(db: Session, notification_id: int, notification_update: NotificationUpdate) -> Notification:
    db_notification = get_notification_by_id(db, notification_id)
    if db_notification:
        for key, value in notification_update.dict(exclude_unset=True).items():
            setattr(db_notification, key, value)
        db.commit()
        db.refresh(db_notification)
    return db_notification

def delete_notification(db: Session, notification_id: int) -> bool:
    db_notification = get_notification_by_id(db, notification_id)
    if db_notification:
        db.delete(db_notification)
        db.commit()
        return True
    return False