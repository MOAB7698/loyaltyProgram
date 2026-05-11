from typing import List, Optional
from sqlalchemy import select, and_, update
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime

from app.models import Notification
from app.repositories.base import BaseRepository
from app.schemas.notification import NotificationCreate, NotificationUpdate


class NotificationRepository(BaseRepository[Notification, NotificationCreate, NotificationUpdate]):
    def __init__(self, db: AsyncSession):
        super().__init__(Notification, db)

    async def get_pending_notifications(self, limit: int = 100) -> List[Notification]:
        query = select(Notification).where(
            Notification.status == 'pending'
        ).order_by(Notification.created_at.asc()).limit(limit)

        result = await self.db.execute(query)
        return result.scalars().all()

    async def mark_as_sent(self, notification_id: int, provider: str) -> bool:
        query = update(Notification).where(
            Notification.id == notification_id,
            Notification.status == 'pending'
        ).values(
            status='sent',
            sent_at=datetime.utcnow(),
            provider=provider
        )

        result = await self.db.execute(query)
        await self.db.flush()
        return result.rowcount > 0

    async def mark_as_failed(self, notification_id: int) -> bool:
        query = update(Notification).where(
            Notification.id == notification_id
        ).values(status='failed')

        result = await self.db.execute(query)
        await self.db.flush()
        return result.rowcount > 0

    async def get_customer_notifications(
        self,
        customer_id: int,
        status: Optional[str] = None,
        skip: int = 0,
        limit: int = 50
    ) -> List[Notification]:
        query = select(Notification).where(Notification.customer_id == customer_id)

        if status:
            query = query.where(Notification.status == status)

        query = query.order_by(Notification.created_at.desc()).offset(skip).limit(limit)
        result = await self.db.execute(query)
        return result.scalars().all()