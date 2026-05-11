from .celery_app import celery_app
from ..database import SessionLocal
from ..services.notification_service import NotificationService
from ..utils.logger import get_logger

logger = get_logger()

@celery_app.task
def send_notification_task(notification_id: int):
    db = SessionLocal()
    try:
        notification_service = NotificationService(db)
        notification_service.send_notification(notification_id)
        logger.info(f"Notification {notification_id} sent successfully")
    except Exception as e:
        logger.error(f"Failed to send notification {notification_id}: {str(e)}")
    finally:
        db.close()

@celery_app.task
def process_loyalty_points_task(purchase_id: int):
    db = SessionLocal()
    try:
        # Import here to avoid circular imports
        from ..services.loyalty_service import LoyaltyService
        loyalty_service = LoyaltyService(db)
        loyalty_service.calculate_and_award_points(purchase_id)
        logger.info(f"Loyalty points processed for purchase {purchase_id}")
    except Exception as e:
        logger.error(f"Failed to process loyalty points for purchase {purchase_id}: {str(e)}")
    finally:
        db.close()