from typing import List, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.services.loyalty import LoyaltyService
from app.schemas.loyalty import (
    LoyaltyRuleCreate, LoyaltyRuleUpdate, LoyaltyRuleResponse,
    PointTransactionCreate, PointsCalculationRequest, PointsCalculationResponse,
    CustomerTierCreate, CustomerTierUpdate, CustomerTierResponse,
    CustomerTierAssignmentCreate
)
from app.core.dependencies import get_current_business_owner

router = APIRouter()


# Rule endpoints
@router.post("/rules/", response_model=dict)
async def create_rule(
    rule_data: LoyaltyRuleCreate,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_business_owner)
) -> Any:
    """Create a new loyalty rule."""
    loyalty_service = LoyaltyService(db)

    try:
        rule = await loyalty_service.create_rule(rule_data)
        return rule
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/rules/", response_model=List[dict])
async def get_rules(
    rule_type: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_business_owner)
) -> Any:
    """Get all active loyalty rules."""
    loyalty_service = LoyaltyService(db)
    rules = await loyalty_service.get_active_rules(rule_type)
    return rules


@router.get("/rules/{rule_id}", response_model=dict)
async def get_rule(
    rule_id: int,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_business_owner)
) -> Any:
    """Get loyalty rule by ID."""
    loyalty_service = LoyaltyService(db)
    rule = await loyalty_service.get_rule(rule_id)

    if not rule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Rule not found"
        )

    return rule


@router.put("/rules/{rule_id}", response_model=dict)
async def update_rule(
    rule_id: int,
    rule_data: LoyaltyRuleUpdate,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_business_owner)
) -> Any:
    """Update loyalty rule."""
    loyalty_service = LoyaltyService(db)
    rule = await loyalty_service.update_rule(rule_id, rule_data)

    if not rule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Rule not found"
        )

    return rule


@router.delete("/rules/{rule_id}")
async def delete_rule(
    rule_id: int,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_business_owner)
) -> Any:
    """Delete loyalty rule."""
    loyalty_service = LoyaltyService(db)
    deleted = await loyalty_service.delete_rule(rule_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Rule not found"
        )

    return {"message": "Rule deleted successfully"}


# Points endpoints
@router.post("/points/calculate", response_model=PointsCalculationResponse)
async def calculate_points(
    request: PointsCalculationRequest,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_business_owner)
) -> Any:
    """Calculate points for a purchase."""
    loyalty_service = LoyaltyService(db)

    try:
        result = await loyalty_service.calculate_points(request)
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/points/award")
async def award_points(
    customer_id: int,
    points: int,
    transaction_type: str = "manual",
    rule_id: Optional[int] = None,
    description: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_business_owner)
) -> Any:
    """Manually award points to customer."""
    loyalty_service = LoyaltyService(db)

    try:
        transaction = await loyalty_service.award_points(
            customer_id, points, transaction_type, rule_id, description=description
        )
        return transaction
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/points/customer/{customer_id}")
async def get_customer_points_history(
    customer_id: int,
    transaction_type: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_business_owner)
) -> Any:
    """Get customer's points transaction history."""
    loyalty_service = LoyaltyService(db)
    transactions = await loyalty_service.get_customer_points_history(
        customer_id, transaction_type, skip, limit
    )
    return transactions


@router.get("/points/customer/{customer_id}/balance")
async def get_customer_balance(
    customer_id: int,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_business_owner)
) -> Any:
    """Get customer's current points balance."""
    loyalty_service = LoyaltyService(db)
    balance = await loyalty_service.get_customer_balance(customer_id)
    return {"customer_id": customer_id, "balance": balance}


# Tier endpoints
@router.post("/tiers/", response_model=dict)
async def create_tier(
    tier_data: CustomerTierCreate,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_business_owner)
) -> Any:
    """Create a new customer tier."""
    loyalty_service = LoyaltyService(db)

    try:
        tier = await loyalty_service.create_tier(tier_data)
        return tier
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/tiers/", response_model=List[dict])
async def get_tiers(
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_business_owner)
) -> Any:
    """Get all customer tiers."""
    from app.repositories.loyalty import CustomerTierRepository
    tier_repo = CustomerTierRepository(db)
    tiers = await tier_repo.get_multi()
    return [tier.__dict__ for tier in tiers]


@router.get("/tiers/{tier_id}", response_model=dict)
async def get_tier(
    tier_id: int,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_business_owner)
) -> Any:
    """Get customer tier by ID."""
    loyalty_service = LoyaltyService(db)
    tier = await loyalty_service.get_tier(tier_id)

    if not tier:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tier not found"
        )

    return tier


@router.put("/tiers/{tier_id}", response_model=dict)
async def update_tier(
    tier_id: int,
    tier_data: CustomerTierUpdate,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_business_owner)
) -> Any:
    """Update customer tier."""
    loyalty_service = LoyaltyService(db)
    tier = await loyalty_service.update_tier(tier_id, tier_data)

    if not tier:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tier not found"
        )

    return tier


@router.delete("/tiers/{tier_id}")
async def delete_tier(
    tier_id: int,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_business_owner)
) -> Any:
    """Delete customer tier."""
    loyalty_service = LoyaltyService(db)
    deleted = await loyalty_service.delete_tier(tier_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tier not found"
        )

    return {"message": "Tier deleted successfully"}


@router.post("/tiers/assign/{customer_id}")
async def assign_customer_tier(
    customer_id: int,
    tier_id: int,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_business_owner)
) -> Any:
    """Assign a tier to a customer."""
    loyalty_service = LoyaltyService(db)

    try:
        assignment = await loyalty_service.assign_customer_tier(customer_id, tier_id)
        return assignment
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/tiers/auto-assign/{customer_id}")
async def auto_assign_customer_tier(
    customer_id: int,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_business_owner)
) -> Any:
    """Automatically assign the highest eligible tier to a customer."""
    loyalty_service = LoyaltyService(db)
    assignment = await loyalty_service.auto_assign_customer_tier(customer_id)

    if not assignment:
        return {"message": "No tier upgrade available"}

    return assignment