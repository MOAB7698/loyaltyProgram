from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey
from app.database import Base

class LoyaltyRule(Base):
    __tablename__ = "loyalty_rules"
    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id"), nullable=False)
    rule_type = Column(String, nullable=False)  # e.g., 'purchase', 'referral'
    condition = Column(String, nullable=False)  # e.g., 'amount > 100'
    points = Column(Float, nullable=False)
    is_active = Column(Boolean, default=True)