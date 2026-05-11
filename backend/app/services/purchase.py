from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime

from app.repositories.purchase import PurchaseRepository
from app.repositories.customer import CustomerRepository
from app.services.loyalty import LoyaltyService
from app.schemas.purchase import PurchaseCreate, PurchaseUpdate, PurchaseListResponse, PurchaseResponse


class PurchaseService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.purchase_repo = PurchaseRepository(db)
        self.customer_repo = CustomerRepository(db)
        self.loyalty_service = LoyaltyService(db)

    async def create_purchase(self, purchase_data: PurchaseCreate) -> PurchaseResponse:
        # Verify customer exists
        customer = await self.customer_repo.get(purchase_data.customer_id)
        if not customer:
            raise ValueError("Customer not found")

        # Create purchase
        purchase = await self.purchase_repo.create(purchase_data)

        # Calculate and award points
        try:
            from app.schemas.loyalty import PointsCalculationRequest
            calc_request = PointsCalculationRequest(
                customer_id=purchase_data.customer_id,
                purchase_amount=purchase_data.amount
            )
            calc_result = await self.loyalty_service.calculate_points(calc_request)

            if calc_result.final_points > 0:
                await self.loyalty_service.award_points(
                    customer_id=purchase_data.customer_id,
                    points=calc_result.final_points,
                    transaction_type="earned",
                    purchase_id=purchase.id,
                    description=f"Points earned from purchase #{purchase.id}"
                )

            # Update customer stats
            await self.customer_repo.update_loyalty_stats(
                purchase_data.customer_id,
                0,  # points already updated
                float(purchase_data.amount)
            )

            # Check for tier upgrade
            await self.loyalty_service.auto_assign_customer_tier(purchase_data.customer_id)

        except Exception as e:
            # Log error but don't fail the purchase
            print(f"Error processing loyalty points: {e}")

        return PurchaseResponse.model_validate(purchase)

    async def get_purchase(self, purchase_id: int) -> Optional[PurchaseResponse]:
        purchase = await self.purchase_repo.get(purchase_id)
        if not purchase:
            return None
        return PurchaseResponse.model_validate(purchase)

    async def update_purchase(self, purchase_id: int, purchase_data: PurchaseUpdate) -> Optional[PurchaseResponse]:
        purchase = await self.purchase_repo.get(purchase_id)
        if not purchase:
            return None

        updated_purchase = await self.purchase_repo.update(purchase, purchase_data)
        return PurchaseResponse.model_validate(updated_purchase)

    async def delete_purchase(self, purchase_id: int) -> bool:
        return await self.purchase_repo.delete(purchase_id) is not None

    async def get_customer_purchases(
        self,
        customer_id: int,
        skip: int = 0,
        limit: int = 10
    ) -> List[PurchaseResponse]:
        purchases = await self.purchase_repo.get_by_customer(customer_id, skip, limit)
        return [PurchaseResponse.model_validate(p) for p in purchases]

    async def get_recent_purchases(self, days: int = 30, skip: int = 0, limit: int = 50) -> List[PurchaseResponse]:
        purchases = await self.purchase_repo.get_recent_purchases(days, skip, limit)
        return [PurchaseResponse.model_validate(p) for p in purchases]