from app.core.celery_app import celery_app
from app.core.database import get_db
from app.services.notification import NotificationService
import logging

logger = logging.getLogger(__name__)


@celery_app.task(name="send_notification")
def send_notification(notification_id: int):
    """Send a single notification."""
    import asyncio

    async def _send():
        async for db in get_db():
            notification_service = NotificationService(db)
            success = await notification_service.send_notification(notification_id)

            if success:
                logger.info(f"Notification {notification_id} sent successfully")
            else:
                logger.error(f"Failed to send notification {notification_id}")
            break

    asyncio.run(_send())


@celery_app.task(name="process_pending_notifications")
def process_pending_notifications():
    """Process all pending notifications."""
    import asyncio

    async def _process():
        async for db in get_db():
            notification_service = NotificationService(db)
            result = await notification_service.process_pending_notifications()

            logger.info(f"Processed notifications: {result}")
            break

    asyncio.run(_process())


@celery_app.task(name="send_bulk_notifications")
def send_bulk_notifications(notification_ids: list):
    """Send multiple notifications."""
    import asyncio

    async def _send_bulk():
        async for db in get_db():
            notification_service = NotificationService(db)
            result = await notification_service.send_bulk_notifications(notification_ids)

            logger.info(f"Bulk notification result: {result}")
            break

    asyncio.run(_send_bulk())