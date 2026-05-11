from sqlalchemy import Column, Integer, String, Boolean, TIMESTAMP, func, Text, DECIMAL, DATE, JSON, ARRAY, ForeignKey, Index, CheckConstraint
from sqlalchemy.orm import relationship
from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    first_name = Column(String(100))
    last_name = Column(String(100))
    role = Column(String(50), nullable=False)
    is_active = Column(Boolean, default=True)
    last_login = Column(TIMESTAMP)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    __table_args__ = (
        CheckConstraint("role IN ('super_admin', 'business_owner', 'staff')", name="check_user_role"),
    )


class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    mobile = Column(String(20), unique=True, nullable=False, index=True)
    customer_type_id = Column(Integer, ForeignKey("customer_types.id"))
    birth_date = Column(DATE)
    gender = Column(String(10))
    city = Column(String(100))
    tags = Column(ARRAY(String))
    description = Column(Text)
    total_spending = Column(DECIMAL(12, 2), default=0)
    purchase_count = Column(Integer, default=0)
    loyalty_points = Column(Integer, default=0)
    current_tier_id = Column(Integer, ForeignKey("customer_tiers.id"))
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    deleted_at = Column(TIMESTAMP)

    # Relationships
    customer_type = relationship("CustomerType")
    current_tier = relationship("CustomerTier")
    purchases = relationship("Purchase", back_populates="customer")
    point_transactions = relationship("PointTransaction", back_populates="customer")
    notifications = relationship("Notification", back_populates="customer")
    tier_assignments = relationship("CustomerTierAssignment", back_populates="customer")

    __table_args__ = (
        CheckConstraint("gender IN ('male', 'female', 'other')", name="check_gender"),
        Index("idx_customers_deleted", "deleted_at", postgresql_where="deleted_at IS NULL"),
    )


class CustomerType(Base):
    __tablename__ = "customer_types"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    is_custom = Column(Boolean, default=False)
    created_at = Column(TIMESTAMP, server_default=func.now())


class Purchase(Base):
    __tablename__ = "purchases"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    amount = Column(DECIMAL(12, 2), nullable=False)
    purchase_date = Column(TIMESTAMP, nullable=False)
    description = Column(Text)
    invoice_number = Column(String(100))
    staff_name = Column(String(100))
    branch = Column(String(100))
    created_at = Column(TIMESTAMP, server_default=func.now())

    # Relationships
    customer = relationship("Customer", back_populates="purchases")
    point_transactions = relationship("PointTransaction", back_populates="purchase")

    __table_args__ = (
        Index("idx_purchases_customer_date", "customer_id", "purchase_date"),
    )


class LoyaltyRule(Base):
    __tablename__ = "loyalty_rules"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    rule_type = Column(String(50), nullable=False)
    config = Column(JSON, nullable=False)
    priority = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    expiration_date = Column(TIMESTAMP)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    # Relationships
    point_transactions = relationship("PointTransaction", back_populates="rule")


class PointTransaction(Base):
    __tablename__ = "point_transactions"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    points = Column(Integer, nullable=False)
    transaction_type = Column(String(20), nullable=False)
    rule_id = Column(Integer, ForeignKey("loyalty_rules.id"))
    purchase_id = Column(Integer, ForeignKey("purchases.id"))
    description = Column(Text)
    created_at = Column(TIMESTAMP, server_default=func.now())

    # Relationships
    customer = relationship("Customer", back_populates="point_transactions")
    rule = relationship("LoyaltyRule", back_populates="point_transactions")
    purchase = relationship("Purchase", back_populates="point_transactions")

    __table_args__ = (
        CheckConstraint("transaction_type IN ('earned', 'used', 'expired', 'manual')", name="check_transaction_type"),
        Index("idx_point_transactions_customer", "customer_id"),
    )


class CustomerTier(Base):
    __tablename__ = "customer_tiers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    min_spending = Column(DECIMAL(12, 2))
    min_purchases = Column(Integer)
    points_required = Column(Integer)
    multiplier = Column(DECIMAL(3, 2), default=1.0)
    benefits = Column(Text)
    created_at = Column(TIMESTAMP, server_default=func.now())

    # Relationships
    customers = relationship("Customer", back_populates="current_tier")
    assignments = relationship("CustomerTierAssignment", back_populates="tier")


class CustomerTierAssignment(Base):
    __tablename__ = "customer_tier_assignments"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    tier_id = Column(Integer, ForeignKey("customer_tiers.id"), nullable=False)
    assigned_at = Column(TIMESTAMP, server_default=func.now())

    # Relationships
    customer = relationship("Customer", back_populates="tier_assignments")
    tier = relationship("CustomerTier", back_populates="assignments")


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id", ondelete="CASCADE"))
    notification_type = Column(String(50), nullable=False)
    message = Column(Text, nullable=False)
    sent_at = Column(TIMESTAMP)
    status = Column(String(20), default="pending")
    provider = Column(String(50))
    created_at = Column(TIMESTAMP, server_default=func.now())

    # Relationships
    customer = relationship("Customer", back_populates="notifications")

    __table_args__ = (
        CheckConstraint("status IN ('pending', 'sent', 'failed')", name="check_notification_status"),
        Index("idx_notifications_customer_status", "customer_id", "status"),
    )


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    action = Column(String(50), nullable=False)
    table_name = Column(String(100), nullable=False)
    record_id = Column(Integer, nullable=False)
    old_values = Column(JSON)
    new_values = Column(JSON)
    ip_address = Column(String(45))
    user_agent = Column(Text)
    created_at = Column(TIMESTAMP, server_default=func.now())

    __table_args__ = (
        Index("idx_audit_logs_table_record", "table_name", "record_id"),
    )