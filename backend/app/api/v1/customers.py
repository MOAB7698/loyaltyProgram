from typing import List, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.services.customer import CustomerService
from app.schemas.customer import (
    CustomerCreate, CustomerUpdate, CustomerResponse,
    CustomerSearch, CustomerListResponse
)
from app.core.dependencies import get_current_staff

router = APIRouter()


@router.post("/", response_model=CustomerResponse)
async def create_customer(
    customer_data: CustomerCreate,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_staff)
) -> Any:
    """Create a new customer."""
    customer_service = CustomerService(db)

    try:
        customer = await customer_service.create_customer(customer_data)
        return customer
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/{customer_id}", response_model=CustomerResponse)
async def read_customer(
    customer_id: int,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_staff)
) -> Any:
    """Get customer by ID."""
    customer_service = CustomerService(db)
    customer = await customer_service.get_customer(customer_id)

    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found"
        )

    return customer


@router.put("/{customer_id}", response_model=CustomerResponse)
async def update_customer(
    customer_id: int,
    customer_data: CustomerUpdate,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_staff)
) -> Any:
    """Update customer."""
    customer_service = CustomerService(db)

    try:
        customer = await customer_service.update_customer(customer_id, customer_data)
        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found"
            )
        return customer
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.delete("/{customer_id}")
async def delete_customer(
    customer_id: int,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_staff)
) -> Any:
    """Soft delete customer."""
    customer_service = CustomerService(db)
    deleted = await customer_service.delete_customer(customer_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found"
        )

    return {"message": "Customer deleted successfully"}


@router.post("/search", response_model=CustomerListResponse)
async def search_customers(
    search_params: CustomerSearch,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_staff)
) -> Any:
    """Search and filter customers."""
    customer_service = CustomerService(db)
    result = await customer_service.search_customers(search_params)
    return result


@router.get("/{customer_id}/stats")
async def get_customer_stats(
    customer_id: int,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_staff)
) -> Any:
    """Get customer statistics."""
    customer_service = CustomerService(db)
    stats = await customer_service.get_customer_stats(customer_id)

    if not stats:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found"
        )

    return stats