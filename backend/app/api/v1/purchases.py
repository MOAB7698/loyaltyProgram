from typing import List, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.services.purchase import PurchaseService
from app.schemas.purchase import PurchaseCreate, PurchaseUpdate, PurchaseResponse
from app.core.dependencies import get_current_staff

router = APIRouter()


@router.post("/", response_model=PurchaseResponse)
async def create_purchase(
    purchase_data: PurchaseCreate,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_staff)
) -> Any:
    """Create a new purchase."""
    purchase_service = PurchaseService(db)

    try:
        purchase = await purchase_service.create_purchase(purchase_data)
        return purchase
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/{purchase_id}", response_model=PurchaseResponse)
async def read_purchase(
    purchase_id: int,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_staff)
) -> Any:
    """Get purchase by ID."""
    purchase_service = PurchaseService(db)
    purchase = await purchase_service.get_purchase(purchase_id)

    if not purchase:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Purchase not found"
        )

    return purchase


@router.put("/{purchase_id}", response_model=PurchaseResponse)
async def update_purchase(
    purchase_id: int,
    purchase_data: PurchaseUpdate,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_staff)
) -> Any:
    """Update purchase."""
    purchase_service = PurchaseService(db)
    purchase = await purchase_service.update_purchase(purchase_id, purchase_data)

    if not purchase:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Purchase not found"
        )

    return purchase


@router.delete("/{purchase_id}")
async def delete_purchase(
    purchase_id: int,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_staff)
) -> Any:
    """Delete purchase."""
    purchase_service = PurchaseService(db)
    deleted = await purchase_service.delete_purchase(purchase_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Purchase not found"
        )

    return {"message": "Purchase deleted successfully"}


@router.get("/customer/{customer_id}", response_model=List[PurchaseResponse])
async def get_customer_purchases(
    customer_id: int,
    skip: int = 0,
    limit: int = 10,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_staff)
) -> Any:
    """Get purchases for a specific customer."""
    purchase_service = PurchaseService(db)
    purchases = await purchase_service.get_customer_purchases(customer_id, skip, limit)
    return purchases


@router.get("/recent/", response_model=List[PurchaseResponse])
async def get_recent_purchases(
    days: int = 30,
    skip: int = 0,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_staff)
) -> Any:
    """Get recent purchases."""
    purchase_service = PurchaseService(db)
    purchases = await purchase_service.get_recent_purchases(days, skip, limit)
    return purchases