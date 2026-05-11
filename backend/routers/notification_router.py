from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database.database import get_db
from services.notification_service import *
from schemas.notification_schemas import *
from .dependencies import get_current_active_user, check_permission
from typing import List

router = APIRouter(prefix="/notifications", tags=["notifications"])

@router.get("/", response_model=List[Notification])
def read_notifications(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user = Depends(check_permission("manage_notifications"))):
    notifications = get_notifications(db, skip=skip, limit=limit)
    return notifications

@router.get("/{notification_id}", response_model=Notification)
def read_notification(notification_id: int, db: Session = Depends(get_db), current_user = Depends(check_permission("manage_notifications"))):
    db_notification = get_notification_by_id(db, notification_id)
    if db_notification is None:
        raise HTTPException(status_code=404, detail="Notification not found")
    return db_notification

@router.post("/", response_model=Notification)
def create_notification_endpoint(notification: NotificationCreate, db: Session = Depends(get_db), current_user = Depends(check_permission("manage_notifications"))):
    return create_notification(db, notification)

@router.put("/{notification_id}", response_model=Notification)
def update_notification_endpoint(notification_id: int, notification: NotificationUpdate, db: Session = Depends(get_db), current_user = Depends(check_permission("manage_notifications"))):
    db_notification = update_notification(db, notification_id, notification)
    if db_notification is None:
        raise HTTPException(status_code=404, detail="Notification not found")
    return db_notification

@router.delete("/{notification_id}")
def delete_notification_endpoint(notification_id: int, db: Session = Depends(get_db), current_user = Depends(check_permission("manage_notifications"))):
    success = delete_notification(db, notification_id)
    if not success:
        raise HTTPException(status_code=404, detail="Notification not found")
    return {"message": "Notification deleted"}