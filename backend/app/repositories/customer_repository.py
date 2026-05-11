from sqlalchemy.orm import Session
from app.models import Customer

class CustomerRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_customer_by_id(self, customer_id: int, tenant_id: int):
        return self.db.query(Customer).filter(Customer.id == customer_id, Customer.tenant_id == tenant_id).first()

    def get_customers_by_tenant(self, tenant_id: int, skip: int = 0, limit: int = 100):
        return self.db.query(Customer).filter(Customer.tenant_id == tenant_id).offset(skip).limit(limit).all()

    def create_customer(self, customer: Customer):
        self.db.add(customer)
        self.db.commit()
        self.db.refresh(customer)
        return customer

    def update_customer(self, customer: Customer):
        self.db.commit()
        self.db.refresh(customer)
        return customer

    def delete_customer(self, customer: Customer):
        self.db.delete(customer)
        self.db.commit()