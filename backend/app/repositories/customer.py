from typing import List, Optional, Dict, Any
from sqlalchemy import select, and_, or_, func, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Customer, CustomerType
from app.repositories.base import BaseRepository
from app.schemas.customer import CustomerCreate, CustomerUpdate


class CustomerRepository(BaseRepository[Customer, CustomerCreate, CustomerUpdate]):
    def __init__(self, db: AsyncSession):
        super().__init__(Customer, db)

    async def get_with_relations(self, customer_id: int) -> Optional[Customer]:
        query = select(Customer).options(
            selectinload(Customer.customer_type),
            selectinload(Customer.current_tier)
        ).where(Customer.id == customer_id, Customer.deleted_at.is_(None))
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def search_customers(
        self,
        query: Optional[str] = None,
        customer_type_id: Optional[int] = None,
        city: Optional[str] = None,
        tags: Optional[List[str]] = None,
        min_points: Optional[int] = None,
        max_points: Optional[int] = None,
        tier_id: Optional[int] = None,
        skip: int = 0,
        limit: int = 10
    ) -> List[Customer]:
        sql_query = select(Customer).options(
            selectinload(Customer.customer_type),
            selectinload(Customer.current_tier)
        ).where(Customer.deleted_at.is_(None))

        conditions = []

        if query:
            search_term = f"%{query}%"
            conditions.append(
                or_(
                    Customer.first_name.ilike(search_term),
                    Customer.last_name.ilike(search_term),
                    Customer.mobile.ilike(search_term),
                    Customer.city.ilike(search_term)
                )
            )

        if customer_type_id:
            conditions.append(Customer.customer_type_id == customer_type_id)

        if city:
            conditions.append(Customer.city.ilike(f"%{city}%"))

        if tags:
            # Search for customers with any of the specified tags
            tag_conditions = [Customer.tags.contains([tag]) for tag in tags]
            conditions.append(or_(*tag_conditions))

        if min_points is not None:
            conditions.append(Customer.loyalty_points >= min_points)

        if max_points is not None:
            conditions.append(Customer.loyalty_points <= max_points)

        if tier_id:
            conditions.append(Customer.current_tier_id == tier_id)

        if conditions:
            sql_query = sql_query.where(and_(*conditions))

        sql_query = sql_query.offset(skip).limit(limit).order_by(Customer.created_at.desc())

        result = await self.db.execute(sql_query)
        return result.scalars().all()

    async def count_search_results(
        self,
        query: Optional[str] = None,
        customer_type_id: Optional[int] = None,
        city: Optional[str] = None,
        tags: Optional[List[str]] = None,
        min_points: Optional[int] = None,
        max_points: Optional[int] = None,
        tier_id: Optional[int] = None,
    ) -> int:
        sql_query = select(func.count(Customer.id)).where(Customer.deleted_at.is_(None))

        conditions = []

        if query:
            search_term = f"%{query}%"
            conditions.append(
                or_(
                    Customer.first_name.ilike(search_term),
                    Customer.last_name.ilike(search_term),
                    Customer.mobile.ilike(search_term),
                    Customer.city.ilike(search_term)
                )
            )

        if customer_type_id:
            conditions.append(Customer.customer_type_id == customer_type_id)

        if city:
            conditions.append(Customer.city.ilike(f"%{city}%"))

        if tags:
            tag_conditions = [Customer.tags.contains([tag]) for tag in tags]
            conditions.append(or_(*tag_conditions))

        if min_points is not None:
            conditions.append(Customer.loyalty_points >= min_points)

        if max_points is not None:
            conditions.append(Customer.loyalty_points <= max_points)

        if tier_id:
            conditions.append(Customer.current_tier_id == tier_id)

        if conditions:
            sql_query = sql_query.where(and_(*conditions))

        result = await self.db.execute(sql_query)
        return result.scalar()

    async def soft_delete(self, customer_id: int) -> bool:
        from sqlalchemy import update
        from datetime import datetime

        query = update(Customer).where(
            Customer.id == customer_id,
            Customer.deleted_at.is_(None)
        ).values(deleted_at=datetime.utcnow())

        result = await self.db.execute(query)
        await self.db.flush()
        return result.rowcount > 0

    async def update_loyalty_stats(self, customer_id: int, points_change: int, spending_change: float):
        """Update customer's loyalty points and total spending."""
        from sqlalchemy import update
        from decimal import Decimal

        update_data = {}
        if points_change != 0:
            update_data['loyalty_points'] = Customer.loyalty_points + points_change
        if spending_change != 0:
            update_data['total_spending'] = Customer.total_spending + Decimal(str(spending_change))
            update_data['purchase_count'] = Customer.purchase_count + 1

        if update_data:
            query = update(Customer).where(
                Customer.id == customer_id,
                Customer.deleted_at.is_(None)
            ).values(**update_data)

            result = await self.db.execute(query)
            await self.db.flush()

            if result.rowcount > 0:
                # Return updated customer
                select_query = select(Customer).where(Customer.id == customer_id)
                select_result = await self.db.execute(select_query)
                return select_result.scalar_one_or_none()

        return None