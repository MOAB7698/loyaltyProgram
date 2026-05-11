from typing import List, Optional, Dict, Any
from sqlalchemy import select, and_, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Purchase
from app.repositories.base import BaseRepository
from app.schemas.purchase import PurchaseCreate, PurchaseUpdate


class PurchaseRepository(BaseRepository[Purchase, PurchaseCreate, PurchaseUpdate]):
    def __init__(self, db: AsyncSession):
        super().__init__(Purchase, db)

    async def get_by_customer(
        self,
        customer_id: int,
        skip: int = 0,
        limit: int = 10
    ) -> List[Purchase]:
        query = select(Purchase).where(
            Purchase.customer_id == customer_id
        ).order_by(Purchase.purchase_date.desc()).offset(skip).limit(limit)

        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_customer_total_spending(self, customer_id: int) -> float:
        query = select(func.sum(Purchase.amount)).where(Purchase.customer_id == customer_id)
        result = await self.db.execute(query)
        total = result.scalar()
        return float(total) if total else 0.0

    async def get_customer_purchase_count(self, customer_id: int) -> int:
        query = select(func.count(Purchase.id)).where(Purchase.customer_id == customer_id)
        result = await self.db.execute(query)
        return result.scalar()

    async def get_recent_purchases(
        self,
        days: int = 30,
        skip: int = 0,
        limit: int = 50
    ) -> List[Purchase]:
        from sqlalchemy import text
        query = select(Purchase).where(
            text(f"purchase_date >= CURRENT_DATE - INTERVAL '{days} days'")
        ).order_by(Purchase.purchase_date.desc()).offset(skip).limit(limit)

        result = await self.db.execute(query)
        return result.scalars().all()