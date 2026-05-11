from sqlalchemy.orm import Session
from app.models import Customer

class CustomerService:
    @staticmethod
    def create_customer(db: Session, customer_data, tenant_id: int):
        db_customer = Customer(
            name=customer_data.name,
            email=customer_data.email,
            phone=customer_data.phone,
            tenant_id=tenant_id
        )
        db.add(db_customer)
        db.commit()
        db.refresh(db_customer)
        return db_customer

    @staticmethod
    def get_customers(db: Session, tenant_id: int, skip: int = 0, limit: int = 100):
        return db.query(Customer).filter(Customer.tenant_id == tenant_id).offset(skip).limit(limit).all()

    @staticmethod
    def get_customer_by_id(db: Session, customer_id: int, tenant_id: int):
        return db.query(Customer).filter(Customer.id == customer_id, Customer.tenant_id == tenant_id).first()

    @staticmethod
    def update_customer(db: Session, customer_id: int, customer_data, tenant_id: int):
        customer = CustomerService.get_customer_by_id(db, customer_id, tenant_id)
        if customer:
            for key, value in customer_data.dict(exclude_unset=True).items():
                setattr(customer, key, value)
            db.commit()
            db.refresh(customer)
        return customer

    @staticmethod
    def delete_customer(db: Session, customer_id: int, tenant_id: int):
        customer = CustomerService.get_customer_by_id(db, customer_id, tenant_id)
        if customer:
            db.delete(customer)
            db.commit()
        return customer