from typing import List, Optional, Dict, Any
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime

from app.repositories.loyalty import (
    LoyaltyRuleRepository, PointTransactionRepository,
    CustomerTierRepository, CustomerTierAssignmentRepository
)
from app.schemas.loyalty import (
    LoyaltyRuleCreate, LoyaltyRuleUpdate,
    PointTransactionCreate, PointsCalculationRequest,
    PointsCalculationResponse, CustomerTierCreate,
    CustomerTierUpdate, CustomerTierAssignmentCreate
)


class LoyaltyService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.rule_repo = LoyaltyRuleRepository(db)
        self.points_repo = PointTransactionRepository(db)
        self.tier_repo = CustomerTierRepository(db)
        self.assignment_repo = CustomerTierAssignmentRepository(db)

    # Rule management
    async def create_rule(self, rule_data: LoyaltyRuleCreate) -> Dict[str, Any]:
        rule = await self.rule_repo.create(rule_data)
        return rule.__dict__

    async def get_rule(self, rule_id: int) -> Optional[Dict[str, Any]]:
        rule = await self.rule_repo.get(rule_id)
        return rule.__dict__ if rule else None

    async def update_rule(self, rule_id: int, rule_data: LoyaltyRuleUpdate) -> Optional[Dict[str, Any]]:
        rule = await self.rule_repo.get(rule_id)
        if not rule:
            return None
        updated = await self.rule_repo.update(rule, rule_data)
        return updated.__dict__

    async def delete_rule(self, rule_id: int) -> bool:
        return await self.rule_repo.delete(rule_id) is not None

    async def get_active_rules(self, rule_type: Optional[str] = None) -> List[Dict[str, Any]]:
        rules = await self.rule_repo.get_active_rules(rule_type)
        return [rule.__dict__ for rule in rules]

    # Points calculation and transactions
    async def calculate_points(self, request: PointsCalculationRequest) -> PointsCalculationResponse:
        from app.repositories.customer import CustomerRepository
        customer_repo = CustomerRepository(self.db)

        customer = await customer_repo.get(request.customer_id)
        if not customer:
            raise ValueError("Customer not found")

        # Get active rules
        rules_to_apply = []
        if request.rule_overrides:
            for rule_id in request.rule_overrides:
                rule = await self.rule_repo.get(rule_id)
                if rule and rule.is_active:
                    rules_to_apply.append(rule)
        else:
            rules_to_apply = await self.rule_repo.get_active_rules("per_amount")

        points_earned = 0
        rules_applied = []

        for rule in rules_to_apply:
            rule_points = self._calculate_rule_points(rule, request.purchase_amount)
            if rule_points > 0:
                points_earned += rule_points
                rules_applied.append({
                    "rule_id": rule.id,
                    "rule_name": rule.name,
                    "points": rule_points,
                    "config": rule.config
                })

        # Apply tier multiplier
        tier_multiplier = Decimal('1.0')
        if customer.current_tier:
            tier_multiplier = customer.current_tier.multiplier

        final_points = int(points_earned * tier_multiplier)

        return PointsCalculationResponse(
            points_earned=points_earned,
            rules_applied=rules_applied,
            tier_multiplier=tier_multiplier,
            final_points=final_points
        )

    def _calculate_rule_points(self, rule, amount: Decimal) -> int:
        """Calculate points based on rule configuration."""
        config = rule.config
        points = 0

        if rule.rule_type == "per_amount":
            base_points = config.get("points_per_unit", 0)
            unit_value = config.get("unit_value", 1)
            points = int(amount // unit_value) * base_points

        elif rule.rule_type == "fixed":
            points = config.get("fixed_points", 0)

        elif rule.rule_type == "count_based":
            # This would need purchase count context
            pass

        return points

    async def award_points(
        self,
        customer_id: int,
        points: int,
        transaction_type: str,
        rule_id: Optional[int] = None,
        purchase_id: Optional[int] = None,
        description: Optional[str] = None
    ) -> Dict[str, Any]:
        transaction_data = PointTransactionCreate(
            customer_id=customer_id,
            points=points,
            transaction_type=transaction_type,
            rule_id=rule_id,
            purchase_id=purchase_id,
            description=description
        )

        transaction = await self.points_repo.create(transaction_data)

        # Update customer points
        from app.repositories.customer import CustomerRepository
        customer_repo = CustomerRepository(self.db)
        await customer_repo.update_loyalty_stats(customer_id, points if transaction_type in ['earned', 'manual'] else -points, 0)

        return transaction.__dict__

    async def get_customer_points_history(
        self,
        customer_id: int,
        transaction_type: Optional[str] = None,
        skip: int = 0,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        transactions = await self.points_repo.get_by_customer(
            customer_id, transaction_type, skip, limit
        )
        return [t.__dict__ for t in transactions]

    async def get_customer_balance(self, customer_id: int) -> int:
        return await self.points_repo.get_customer_balance(customer_id)

    # Tier management
    async def create_tier(self, tier_data: CustomerTierCreate) -> Dict[str, Any]:
        tier = await self.tier_repo.create(tier_data)
        return tier.__dict__

    async def get_tier(self, tier_id: int) -> Optional[Dict[str, Any]]:
        tier = await self.tier_repo.get(tier_id)
        return tier.__dict__ if tier else None

    async def update_tier(self, tier_id: int, tier_data: CustomerTierUpdate) -> Optional[Dict[str, Any]]:
        tier = await self.tier_repo.get(tier_id)
        if not tier:
            return None
        updated = await self.tier_repo.update(tier, tier_data)
        return updated.__dict__

    async def delete_tier(self, tier_id: int) -> bool:
        return await self.tier_repo.delete(tier_id) is not None

    async def assign_customer_tier(self, customer_id: int, tier_id: int) -> Dict[str, Any]:
        # Get customer stats for eligibility check
        from app.repositories.customer import CustomerRepository
        from app.repositories.purchase import PurchaseRepository

        customer_repo = CustomerRepository(self.db)
        purchase_repo = PurchaseRepository(self.db)

        customer = await customer_repo.get(customer_id)
        if not customer:
            raise ValueError("Customer not found")

        total_spending = await purchase_repo.get_customer_total_spending(customer_id)
        purchase_count = await purchase_repo.get_customer_purchase_count(customer_id)
        points = customer.loyalty_points

        tier = await self.tier_repo.get(tier_id)
        if not tier:
            raise ValueError("Tier not found")

        # Check eligibility
        eligible = True
        if tier.min_spending and total_spending < tier.min_spending:
            eligible = False
        if tier.min_purchases and purchase_count < tier.min_purchases:
            eligible = False
        if tier.points_required and points < tier.points_required:
            eligible = False

        if not eligible:
            raise ValueError("Customer does not meet tier requirements")

        # Create assignment
        assignment_data = CustomerTierAssignmentCreate(
            customer_id=customer_id,
            tier_id=tier_id
        )
        assignment = await self.assignment_repo.create(assignment_data)

        # Update customer's current tier
        customer.current_tier_id = tier_id
        await self.db.flush()

        return assignment.__dict__

    async def auto_assign_customer_tier(self, customer_id: int) -> Optional[Dict[str, Any]]:
        from app.repositories.customer import CustomerRepository
        from app.repositories.purchase import PurchaseRepository

        customer_repo = CustomerRepository(self.db)
        purchase_repo = PurchaseRepository(self.db)

        customer = await customer_repo.get(customer_id)
        if not customer:
            return None

        total_spending = await purchase_repo.get_customer_total_spending(customer_id)
        purchase_count = await purchase_repo.get_customer_purchase_count(customer_id)
        points = customer.loyalty_points

        tier = await self.tier_repo.get_highest_eligible_tier(total_spending, purchase_count, points)

        if tier and tier.id != customer.current_tier_id:
            return await self.assign_customer_tier(customer_id, tier.id)

        return None