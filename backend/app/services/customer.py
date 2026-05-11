from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.customer import CustomerRepository
from app.schemas.customer import (
    CustomerCreate, CustomerUpdate, CustomerSearch,
    CustomerListResponse, CustomerResponse
)


class CustomerService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.customer_repo = CustomerRepository(db)

    async def create_customer(self, customer_data: CustomerCreate) -> CustomerResponse:
        # Check if mobile already exists
        existing = await self.customer_repo.exists(mobile=customer_data.mobile)
        if existing:
            raise ValueError("Customer with this mobile number already exists")

        customer = await self.customer_repo.create(customer_data)
        return CustomerResponse.model_validate(customer)

    async def get_customer(self, customer_id: int) -> Optional[CustomerResponse]:
        customer = await self.customer_repo.get_with_relations(customer_id)
        if not customer:
            return None
        return CustomerResponse.model_validate(customer)

    async def update_customer(self, customer_id: int, customer_data: CustomerUpdate) -> Optional[CustomerResponse]:
        customer = await self.customer_repo.get(customer_id)
        if not customer:
            return None

        # Check mobile uniqueness if being updated
        if customer_data.mobile and customer_data.mobile != customer.mobile:
            existing = await self.customer_repo.exists(mobile=customer_data.mobile)
            if existing:
                raise ValueError("Customer with this mobile number already exists")

        updated_customer = await self.customer_repo.update(customer, customer_data)
        return CustomerResponse.model_validate(updated_customer)

    async def delete_customer(self, customer_id: int) -> bool:
        return await self.customer_repo.soft_delete(customer_id)

    async def search_customers(self, search_params: CustomerSearch) -> CustomerListResponse:
        customers = await self.customer_repo.search_customers(
            query=search_params.query,
            customer_type_id=search_params.customer_type_id,
            city=search_params.city,
            tags=search_params.tags,
            min_points=search_params.min_points,
            max_points=search_params.max_points,
            tier_id=search_params.tier_id,
            skip=(search_params.page - 1) * search_params.limit,
            limit=search_params.limit
        )

        total = await self.customer_repo.count_search_results(
            query=search_params.query,
            customer_type_id=search_params.customer_type_id,
            city=search_params.city,
            tags=search_params.tags,
            min_points=search_params.min_points,
            max_points=search_params.max_points,
            tier_id=search_params.tier_id,
        )

        pages = (total + search_params.limit - 1) // search_params.limit

        return CustomerListResponse(
            items=[CustomerResponse.model_validate(c) for c in customers],
            total=total,
            page=search_params.page,
            limit=search_params.limit,
            pages=pages
        )

    async def get_customer_stats(self, customer_id: int) -> Optional[dict]:
        customer = await self.customer_repo.get(customer_id)
        if not customer:
            return None

        # Get additional stats from purchases
        from app.repositories.purchase import PurchaseRepository
        purchase_repo = PurchaseRepository(self.db)

        total_spending = await purchase_repo.get_customer_total_spending(customer_id)
        purchase_count = await purchase_repo.get_customer_purchase_count(customer_id)

        return {
            "customer_id": customer_id,
            "total_spending": total_spending,
            "purchase_count": purchase_count,
            "loyalty_points": customer.loyalty_points,
            "current_tier": customer.current_tier.name if customer.current_tier else None,
        }