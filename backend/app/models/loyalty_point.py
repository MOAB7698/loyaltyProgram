from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, Float, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..database import Base


class LoyaltyRule(Base):
    __tablename__ = "loyalty_rules"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(Text)
    condition = Column(JSON, nullable=False)  # e.g., {"min_purchase": 100, "multiplier": 1.5}
    points_per_unit = Column(Float, default=1.0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class LoyaltyTransaction(Base):
    __tablename__ = "loyalty_transactions"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    points = Column(Float, nullable=False)
    transaction_type = Column(String, nullable=False)  # earn, redeem, expire
    description = Column(String)
    transaction_date = Column(DateTime(timezone=True), server_default=func.now())
    rule_id = Column(Integer, ForeignKey("loyalty_rules.id"))

    customer = relationship("Customer", back_populates="loyalty_transactions")
    rule = relationship("LoyaltyRule")