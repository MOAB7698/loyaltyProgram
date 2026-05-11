from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from datetime import date, datetime
from decimal import Decimal


class DashboardStats(BaseModel):
    total_customers: int
    active_customers: int
    total_purchases: int
    total_revenue: Decimal
    total_points_issued: int
    average_purchase_value: Decimal
    customer_retention_rate: Decimal
    top_spending_customers: int


class RevenueChartData(BaseModel):
    date: date
    revenue: Decimal
    purchases: int


class PointsChartData(BaseModel):
    date: date
    points_earned: int
    points_used: int


class CustomerTierDistribution(BaseModel):
    tier_name: str
    count: int
    percentage: Decimal


class TopCustomersData(BaseModel):
    customer_id: int
    customer_name: str
    total_spending: Decimal
    loyalty_points: int
    last_purchase: Optional[datetime]


class DashboardResponse(BaseModel):
    stats: DashboardStats
    revenue_chart: List[RevenueChartData]
    points_chart: List[PointsChartData]
    tier_distribution: List[CustomerTierDistribution]
    top_customers: List[TopCustomersData]


class AnalyticsQuery(BaseModel):
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    customer_type_id: Optional[int] = None
    tier_id: Optional[int] = None
    city: Optional[str] = None


class CustomerSegment(BaseModel):
    segment_name: str
    customer_count: int
    avg_spending: Decimal
    avg_points: int
    retention_rate: Decimal


class SegmentationResponse(BaseModel):
    segments: List[CustomerSegment]