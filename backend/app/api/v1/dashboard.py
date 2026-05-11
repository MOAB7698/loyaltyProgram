from typing import Any
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import date

from app.core.database import get_db
from app.services.dashboard import DashboardService
from app.schemas.dashboard import DashboardResponse
from app.core.dependencies import get_current_staff

router = APIRouter()


@router.get("/", response_model=DashboardResponse)
async def get_dashboard(
    start_date: date = None,
    end_date: date = None,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_staff)
) -> Any:
    """Get dashboard data and analytics."""
    dashboard_service = DashboardService(db)
    data = await dashboard_service.get_dashboard_data(start_date, end_date)
    return data


@router.get("/stats")
async def get_dashboard_stats(
    start_date: date = None,
    end_date: date = None,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_staff)
) -> Any:
    """Get dashboard statistics only."""
    dashboard_service = DashboardService(db)
    stats = await dashboard_service._get_dashboard_stats(start_date or date.today(), end_date or date.today())
    return stats


@router.get("/charts/revenue")
async def get_revenue_chart(
    start_date: date = None,
    end_date: date = None,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_staff)
) -> Any:
    """Get revenue chart data."""
    dashboard_service = DashboardService(db)
    data = await dashboard_service._get_revenue_chart_data(start_date or date.today(), end_date or date.today())
    return data


@router.get("/charts/points")
async def get_points_chart(
    start_date: date = None,
    end_date: date = None,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_staff)
) -> Any:
    """Get points chart data."""
    dashboard_service = DashboardService(db)
    data = await dashboard_service._get_points_chart_data(start_date or date.today(), end_date or date.today())
    return data


@router.get("/tier-distribution")
async def get_tier_distribution(
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_staff)
) -> Any:
    """Get customer tier distribution."""
    dashboard_service = DashboardService(db)
    data = await dashboard_service._get_tier_distribution()
    return data


@router.get("/top-customers")
async def get_top_customers(
    limit: int = 10,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_staff)
) -> Any:
    """Get top customers by spending."""
    dashboard_service = DashboardService(db)
    data = await dashboard_service._get_top_customers(limit)
    return data