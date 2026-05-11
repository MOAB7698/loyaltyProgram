from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.notification import NotificationRepository
from app.schemas.notification import NotificationCreate, NotificationUpdate, NotificationResponse
from app.core.celery_app import celery_app


class NotificationService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.notification_repo = NotificationRepository(db)

    async def create_notification(self, notification_data: NotificationCreate) -> NotificationResponse:
        notification = await self.notification_repo.create(notification_data)

        # Queue notification for sending
        self._queue_notification(notification.id)

        return NotificationResponse.model_validate(notification)

    async def get_notification(self, notification_id: int) -> Optional[NotificationResponse]:
        notification = await self.notification_repo.get(notification_id)
        if not notification:
            return None
        return NotificationResponse.model_validate(notification)

    async def update_notification(
        self,
        notification_id: int,
        notification_data: NotificationUpdate
    ) -> Optional[NotificationResponse]:
        notification = await self.notification_repo.get(notification_id)
        if not notification:
            return None

        updated = await self.notification_repo.update(notification, notification_data)
        return NotificationResponse.model_validate(updated)

    async def send_notification(self, notification_id: int) -> bool:
        """Send a single notification."""
        notification = await self.notification_repo.get(notification_id)
        if not notification or notification.status != 'pending':
            return False

        try:
            # Here you would integrate with SMS provider
            # For now, we'll just mark as sent
            success = await self._send_sms(notification.message, notification.customer.mobile if notification.customer else None)
            if success:
                await self.notification_repo.mark_as_sent(notification_id, "mock_provider")
                return True
            else:
                await self.notification_repo.mark_as_failed(notification_id)
                return False
        except Exception as e:
            await self.notification_repo.mark_as_failed(notification_id)
            return False

    async def send_bulk_notifications(self, notification_ids: List[int]) -> Dict[str, int]:
        """Send multiple notifications."""
        sent = 0
        failed = 0

        for notification_id in notification_ids:
            if await self.send_notification(notification_id):
                sent += 1
            else:
                failed += 1

        return {"sent": sent, "failed": failed}

    async def get_customer_notifications(
        self,
        customer_id: int,
        status: Optional[str] = None,
        skip: int = 0,
        limit: int = 50
    ) -> List[NotificationResponse]:
        notifications = await self.notification_repo.get_customer_notifications(
            customer_id, status, skip, limit
        )
        return [NotificationResponse.model_validate(n) for n in notifications]

    async def process_pending_notifications(self, limit: int = 100) -> Dict[str, int]:
        """Process pending notifications (called by Celery task)."""
        notifications = await self.notification_repo.get_pending_notifications(limit)
        notification_ids = [n.id for n in notifications]

        return await self.send_bulk_notifications(notification_ids)

    def _queue_notification(self, notification_id: int):
        """Queue notification for background processing."""
        celery_app.send_task(
            "app.tasks.send_notification",
            args=[notification_id],
            queue="notifications"
        )

    async def _send_sms(self, message: str, phone_number: Optional[str]) -> bool:
        """Mock SMS sending - replace with actual SMS provider integration."""
        if not phone_number:
            return False

        # Here you would integrate with actual SMS provider like Twilio, Kavenegar, etc.
        # For now, just simulate success
        print(f"Sending SMS to {phone_number}: {message}")
        return True

    # Template methods for common notifications
    async def send_welcome_notification(self, customer_id: int) -> Optional[NotificationResponse]:
        from app.repositories.customer import CustomerRepository
        customer_repo = CustomerRepository(self.db)
        customer = await customer_repo.get(customer_id)

        if not customer:
            return None

        message = f"Welcome {customer.first_name}! Thank you for joining our loyalty program."
        notification_data = NotificationCreate(
            customer_id=customer_id,
            notification_type="welcome",
            message=message
        )

        return await self.create_notification(notification_data)

    async def send_birthday_notification(self, customer_id: int) -> Optional[NotificationResponse]:
        from app.repositories.customer import CustomerRepository
        customer_repo = CustomerRepository(self.db)
        customer = await customer_repo.get(customer_id)

        if not customer:
            return None

        message = f"Happy Birthday {customer.first_name}! Enjoy your special day with us."
        notification_data = NotificationCreate(
            customer_id=customer_id,
            notification_type="birthday",
            message=message
        )

        return await self.create_notification(notification_data)

    async def send_points_earned_notification(
        self,
        customer_id: int,
        points: int,
        reason: str = "recent purchase"
    ) -> Optional[NotificationResponse]:
        from app.repositories.customer import CustomerRepository
        customer_repo = CustomerRepository(self.db)
        customer = await customer_repo.get(customer_id)

        if not customer:
            return None

        message = f"Congratulations {customer.first_name}! You earned {points} points from your {reason}."
        notification_data = NotificationCreate(
            customer_id=customer_id,
            notification_type="points_earned",
            message=message
        )

        return await self.create_notification(notification_data)