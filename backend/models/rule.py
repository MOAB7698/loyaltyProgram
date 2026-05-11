from sqlalchemy import Column, Integer, String, Boolean, JSON, DateTime
from datetime import datetime
from database.database import Base

class Rule(Base):
    __tablename__ = "rules"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    condition = Column(JSON, nullable=False)  # e.g., {"amount": ">100"}
    points = Column(Integer, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)