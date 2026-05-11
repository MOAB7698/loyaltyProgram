from typing import List, Optional, Dict, Any
from sqlalchemy import select, and_, func, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import LoyaltyRule, PointTransaction, CustomerTier, CustomerTierAssignment
from app.repositories.base import BaseRepository
from app.schemas.loyalty import (
    LoyaltyRuleCreate, LoyaltyRuleUpdate,
    PointTransactionCreate,
    CustomerTierCreate, CustomerTierUpdate,
    CustomerTierAssignmentCreate
)


class LoyaltyRuleRepository(BaseRepository[LoyaltyRule, LoyaltyRuleCreate, LoyaltyRuleUpdate]):
    def __init__(self, db: AsyncSession):
        super().__init__(LoyaltyRule, db)

    async def get_active_rules(self, rule_type: Optional[str] = None) -> List[LoyaltyRule]:
        query = select(LoyaltyRule).where(LoyaltyRule.is_active == True)

        if rule_type:
            query = query.where(LoyaltyRule.rule_type == rule_type)

        query = query.order_by(LoyaltyRule.priority.desc(), LoyaltyRule.created_at.desc())
        result = await self.db.execute(query)
        return result.scalars().all()


class PointTransactionRepository(BaseRepository[PointTransaction, PointTransactionCreate, Any]):
    def __init__(self, db: AsyncSession):
        super().__init__(PointTransaction, db)

    async def get_by_customer(
        self,
        customer_id: int,
        transaction_type: Optional[str] = None,
        skip: int = 0,
        limit: int = 50
    ) -> List[PointTransaction]:
        query = select(PointTransaction).where(PointTransaction.customer_id == customer_id)

        if transaction_type:
            query = query.where(PointTransaction.transaction_type == transaction_type)

        query = query.order_by(PointTransaction.created_at.desc()).offset(skip).limit(limit)
        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_customer_balance(self, customer_id: int) -> int:
        # Calculate total earned minus used
        earned_query = select(func.coalesce(func.sum(PointTransaction.points), 0)).where(
            and_(
                PointTransaction.customer_id == customer_id,
                PointTransaction.transaction_type.in_(['earned', 'manual'])
            )
        )
        used_query = select(func.coalesce(func.sum(PointTransaction.points), 0)).where(
            and_(
                PointTransaction.customer_id == customer_id,
                PointTransaction.transaction_type == 'used'
            )
        )

        earned_result = await self.db.execute(earned_query)
        used_result = await self.db.execute(used_query)

        earned = earned_result.scalar()
        used = used_result.scalar()

        return earned - used


class CustomerTierRepository(BaseRepository[CustomerTier, CustomerTierCreate, CustomerTierUpdate]):
    def __init__(self, db: AsyncSession):
        super().__init__(CustomerTier, db)

    async def get_eligible_tiers(self, spending: float, purchases: int, points: int) -> List[CustomerTier]:
        """Get tiers that a customer is eligible for based on their stats."""
        query = select(CustomerTier).where(
            and_(
                or_(CustomerTier.min_spending.is_(None), CustomerTier.min_spending <= spending),
                or_(CustomerTier.min_purchases.is_(None), CustomerTier.min_purchases <= purchases),
                or_(CustomerTier.points_required.is_(None), CustomerTier.points_required <= points)
            )
        ).order_by(CustomerTier.points_required.desc())

        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_highest_eligible_tier(self, spending: float, purchases: int, points: int) -> Optional[CustomerTier]:
        tiers = await self.get_eligible_tiers(spending, purchases, points)
        return tiers[0] if tiers else None


class CustomerTierAssignmentRepository(BaseRepository[CustomerTierAssignment, CustomerTierAssignmentCreate, Any]):
    def __init__(self, db: AsyncSession):
        super().__init__(CustomerTierAssignment, db)

    async def get_customer_history(self, customer_id: int) -> List[CustomerTierAssignment]:
        query = select(CustomerTierAssignment).options(
            selectinload(CustomerTierAssignment.tier)
        ).where(
            CustomerTierAssignment.customer_id == customer_id
        ).order_by(CustomerTierAssignment.assigned_at.desc())

        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_current_assignment(self, customer_id: int) -> Optional[CustomerTierAssignment]:
        query = select(CustomerTierAssignment).options(
            selectinload(CustomerTierAssignment.tier)
        ).where(
            CustomerTierAssignment.customer_id == customer_id
        ).order_by(CustomerTierAssignment.assigned_at.desc()).limit(1)

        result = await self.db.execute(query)
        return result.scalar_one_or_none()