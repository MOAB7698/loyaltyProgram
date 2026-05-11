from sqlalchemy.orm import Session
from models.customer import Customer
from typing import List

class CustomerRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self, skip: int = 0, limit: int = 100) -> List[Customer]:
        return self.db.query(Customer).offset(skip).limit(limit).all()

    def search(self, query: str) -> List[Customer]:
        return self.db.query(Customer).filter(
            (Customer.name.ilike(f"%{query}%")) | (Customer.email.ilike(f"%{query}%"))
        ).all()

    def get_by_id(self, customer_id: int) -> Customer:
        return self.db.query(Customer).filter(Customer.id == customer_id).first()

    def get_by_email(self, email: str) -> Customer:
        return self.db.query(Customer).filter(Customer.email == email).first()

    def create(self, customer: Customer) -> Customer:
        self.db.add(customer)
        self.db.commit()
        self.db.refresh(customer)
        return customer

    def update(self, customer: Customer) -> Customer:
        self.db.commit()
        self.db.refresh(customer)
        return customer

    def delete(self, customer: Customer) -> None:
        self.db.delete(customer)
        self.db.commit()