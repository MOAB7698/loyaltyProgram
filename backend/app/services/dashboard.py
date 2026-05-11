from typing import List, Dict, Any
from sqlalchemy import func, select, and_, text, desc
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import date, timedelta
from decimal import Decimal

from app.models import Customer, Purchase, PointTransaction, Notification, CustomerTier
from app.schemas.dashboard import (
    DashboardResponse, DashboardStats, RevenueChartData,
    PointsChartData, CustomerTierDistribution, TopCustomersData
)


class DashboardService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_dashboard_data(
        self,
        start_date: date = None,
        end_date: date = None
    ) -> DashboardResponse:
        """Get comprehensive dashboard data."""

        # Set default date range (last 30 days)
        if not end_date:
            end_date = date.today()
        if not start_date:
            start_date = end_date - timedelta(days=30)

        # Get stats
        stats = await self._get_dashboard_stats(start_date, end_date)

        # Get chart data
        revenue_chart = await self._get_revenue_chart_data(start_date, end_date)
        points_chart = await self._get_points_chart_data(start_date, end_date)

        # Get tier distribution
        tier_distribution = await self._get_tier_distribution()

        # Get top customers
        top_customers = await self._get_top_customers()

        return DashboardResponse(
            stats=stats,
            revenue_chart=revenue_chart,
            points_chart=points_chart,
            tier_distribution=tier_distribution,
            top_customers=top_customers
        )

    async def _get_dashboard_stats(self, start_date: date, end_date: date) -> DashboardStats:
        """Calculate dashboard statistics."""

        # Total customers (active)
        active_customers_query = select(func.count(Customer.id)).where(
            and_(Customer.deleted_at.is_(None))
        )
        active_customers_result = await self.db.execute(active_customers_query)
        total_customers = active_customers_result.scalar()

        # Total purchases and revenue in date range
        purchases_query = select(
            func.count(Purchase.id),
            func.sum(Purchase.amount)
        ).where(
            and_(
                Purchase.purchase_date >= start_date,
                Purchase.purchase_date <= end_date
            )
        )
        purchases_result = await self.db.execute(purchases_query)
        total_purchases, total_revenue = purchases_result.first()
        total_revenue = float(total_revenue or 0)

        # Total points issued
        points_query = select(func.sum(PointTransaction.points)).where(
            and_(
                PointTransaction.transaction_type.in_(['earned', 'manual']),
                PointTransaction.created_at >= start_date,
                PointTransaction.created_at <= end_date
            )
        )
        points_result = await self.db.execute(points_query)
        total_points_issued = points_result.scalar() or 0

        # Average purchase value
        avg_purchase_query = select(func.avg(Purchase.amount)).where(
            and_(
                Purchase.purchase_date >= start_date,
                Purchase.purchase_date <= end_date
            )
        )
        avg_result = await self.db.execute(avg_purchase_query)
        avg_purchase_value = float(avg_result.scalar() or 0)

        # Customer retention rate (simplified - customers with purchases in both periods)
        # This is a simplified calculation
        customer_retention_rate = Decimal('0.75')  # Placeholder

        return DashboardStats(
            total_customers=total_customers,
            active_customers=total_customers,  # Assuming all are active
            total_purchases=total_purchases or 0,
            total_revenue=total_revenue,
            total_points_issued=total_points_issued,
            average_purchase_value=avg_purchase_value,
            customer_retention_rate=customer_retention_rate
        )

    async def _get_revenue_chart_data(self, start_date: date, end_date: date) -> List[RevenueChartData]:
        """Get daily revenue data for charts."""

        # Group purchases by date
        query = select(
            func.date(Purchase.purchase_date).label('date'),
            func.count(Purchase.id).label('purchases'),
            func.sum(Purchase.amount).label('revenue')
        ).where(
            and_(
                Purchase.purchase_date >= start_date,
                Purchase.purchase_date <= end_date
            )
        ).group_by(func.date(Purchase.purchase_date)).order_by(func.date(Purchase.purchase_date))

        result = await self.db.execute(query)
        rows = result.all()

        return [
            RevenueChartData(
                date=row.date,
                revenue=float(row.revenue or 0),
                purchases=row.purchases
            )
            for row in rows
        ]

    async def _get_points_chart_data(self, start_date: date, end_date: date) -> List[PointsChartData]:
        """Get daily points data for charts."""

        # Points earned
        earned_query = select(
            func.date(PointTransaction.created_at).label('date'),
            func.sum(PointTransaction.points).label('points')
        ).where(
            and_(
                PointTransaction.transaction_type.in_(['earned', 'manual']),
                PointTransaction.created_at >= start_date,
                PointTransaction.created_at <= end_date
            )
        ).group_by(func.date(PointTransaction.created_at))

        # Points used
        used_query = select(
            func.date(PointTransaction.created_at).label('date'),
            func.sum(PointTransaction.points).label('points')
        ).where(
            and_(
                PointTransaction.transaction_type == 'used',
                PointTransaction.created_at >= start_date,
                PointTransaction.created_at <= end_date
            )
        ).group_by(func.date(PointTransaction.created_at))

        earned_result = await self.db.execute(earned_query)
        used_result = await self.db.execute(used_query)

        earned_data = {row.date: row.points for row in earned_result.all()}
        used_data = {row.date: row.points for row in used_result.all()}

        # Combine dates
        all_dates = set(earned_data.keys()) | set(used_data.keys())
        sorted_dates = sorted(all_dates)

        return [
            PointsChartData(
                date=d,
                points_earned=earned_data.get(d, 0),
                points_used=used_data.get(d, 0)
            )
            for d in sorted_dates
        ]

    async def _get_tier_distribution(self) -> List[CustomerTierDistribution]:
        """Get customer distribution by tiers."""

        query = select(
            CustomerTier.name,
            func.count(Customer.id).label('count')
        ).join(
            Customer, Customer.current_tier_id == CustomerTier.id
        ).where(
            Customer.deleted_at.is_(None)
        ).group_by(CustomerTier.id, CustomerTier.name)

        result = await self.db.execute(query)
        rows = result.all()

        total_customers = sum(row.count for row in rows)

        return [
            CustomerTierDistribution(
                tier_name=row.name,
                count=row.count,
                percentage=Decimal(row.count / total_customers * 100) if total_customers > 0 else Decimal('0')
            )
            for row in rows
        ]

    async def _get_top_customers(self, limit: int = 10) -> List[TopCustomersData]:
        """Get top customers by spending."""

        query = select(
            Customer.id,
            Customer.first_name,
            Customer.last_name,
            Customer.total_spending,
            Customer.loyalty_points,
            func.max(Purchase.purchase_date).label('last_purchase')
        ).join(
            Purchase, Purchase.customer_id == Customer.id
        ).where(
            Customer.deleted_at.is_(None)
        ).group_by(
            Customer.id, Customer.first_name, Customer.last_name,
            Customer.total_spending, Customer.loyalty_points
        ).order_by(desc(Customer.total_spending)).limit(limit)

        result = await self.db.execute(query)
        rows = result.all()

        return [
            TopCustomersData(
                customer_id=row.id,
                customer_name=f"{row.first_name} {row.last_name}",
                total_spending=row.total_spending,
                loyalty_points=row.loyalty_points,
                last_purchase=row.last_purchase
            )
            for row in rows
        ]