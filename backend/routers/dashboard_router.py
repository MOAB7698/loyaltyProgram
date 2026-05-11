from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database.database import get_db
from services.analytics_service import get_dashboard_stats
from .dependencies import check_permission

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

@router.get("/stats")
def get_stats(db: Session = Depends(get_db), current_user = Depends(check_permission("read_stats"))):
    return get_dashboard_stats(db)