from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.schemas import NotificationCreate, Notification
from app.services import NotificationService
from app.core import get_db
from app.core.dependencies import get_current_active_user

router = APIRouter()

@router.post("/", response_model=Notification)
def create_notification(notification: NotificationCreate, db: Session = Depends(get_db), current_user = Depends(get_current_active_user)):
    return NotificationService.create_notification(db, notification, current_user.tenant_id)

@router.get("/", response_model=list[Notification])
def get_notifications(db: Session = Depends(get_db), current_user = Depends(get_current_active_user)):
    return db.query(Notification).filter(Notification.tenant_id == current_user.tenant_id).all()