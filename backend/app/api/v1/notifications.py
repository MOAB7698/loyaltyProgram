from typing import List, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.services.notification import NotificationService
from app.schemas.notification import NotificationCreate, NotificationUpdate, NotificationResponse
from app.core.dependencies import get_current_business_owner

router = APIRouter()


@router.post("/", response_model=NotificationResponse)
async def create_notification(
    notification_data: NotificationCreate,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_business_owner)
) -> Any:
    """Create and queue a notification."""
    notification_service = NotificationService(db)

    try:
        notification = await notification_service.create_notification(notification_data)
        return notification
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/{notification_id}", response_model=NotificationResponse)
async def get_notification(
    notification_id: int,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_business_owner)
) -> Any:
    """Get notification by ID."""
    notification_service = NotificationService(db)
    notification = await notification_service.get_notification(notification_id)

    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found"
        )

    return notification


@router.put("/{notification_id}", response_model=NotificationResponse)
async def update_notification(
    notification_id: int,
    notification_data: NotificationUpdate,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_business_owner)
) -> Any:
    """Update notification."""
    notification_service = NotificationService(db)
    notification = await notification_service.update_notification(notification_id, notification_data)

    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found"
        )

    return notification


@router.post("/{notification_id}/send")
async def send_notification(
    notification_id: int,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_business_owner)
) -> Any:
    """Send a specific notification."""
    notification_service = NotificationService(db)
    success = await notification_service.send_notification(notification_id)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to send notification"
        )

    return {"message": "Notification sent successfully"}


@router.get("/customer/{customer_id}", response_model=List[NotificationResponse])
async def get_customer_notifications(
    customer_id: int,
    status_filter: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_business_owner)
) -> Any:
    """Get notifications for a specific customer."""
    notification_service = NotificationService(db)
    notifications = await notification_service.get_customer_notifications(
        customer_id, status_filter, skip, limit
    )
    return notifications


@router.post("/welcome/{customer_id}", response_model=NotificationResponse)
async def send_welcome_notification(
    customer_id: int,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_business_owner)
) -> Any:
    """Send welcome notification to customer."""
    notification_service = NotificationService(db)

    try:
        notification = await notification_service.send_welcome_notification(customer_id)
        if not notification:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found"
            )
        return notification
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/birthday/{customer_id}", response_model=NotificationResponse)
async def send_birthday_notification(
    customer_id: int,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_business_owner)
) -> Any:
    """Send birthday notification to customer."""
    notification_service = NotificationService(db)

    try:
        notification = await notification_service.send_birthday_notification(customer_id)
        if not notification:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found"
            )
        return notification
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/points-earned/{customer_id}")
async def send_points_earned_notification(
    customer_id: int,
    points: int,
    reason: str = "recent purchase",
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_business_owner)
) -> Any:
    """Send points earned notification to customer."""
    notification_service = NotificationService(db)

    try:
        notification = await notification_service.send_points_earned_notification(
            customer_id, points, reason
        )
        if not notification:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found"
            )
        return notification
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )