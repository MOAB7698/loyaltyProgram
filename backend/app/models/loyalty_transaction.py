from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class LoyaltyTransaction(Base):
    __tablename__ = "loyalty_transactions"
    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    type = Column(String, nullable=False)  # 'earn' or 'spend'
    points = Column(Float, nullable=False)
    description = Column(String)
    transaction_date = Column(DateTime(timezone=True), server_default=func.now())
    customer = relationship("Customer")