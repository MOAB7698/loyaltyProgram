from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database.database import get_db
from services.customer_service import *
from schemas.customer_schemas import *
from .dependencies import get_current_active_user, check_permission
from typing import List

router = APIRouter(prefix="/customers", tags=["customers"])

@router.get("/", response_model=List[Customer])
def read_customers(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user = Depends(check_permission("read_customers"))):
    customers = get_customers(db, skip=skip, limit=limit)
    return customers

@router.get("/search", response_model=List[Customer])
def search_customers_endpoint(query: str, db: Session = Depends(get_db), current_user = Depends(check_permission("read_customers"))):
    customers = search_customers(db, query)
    return customers

@router.get("/{customer_id}", response_model=Customer)
def read_customer(customer_id: int, db: Session = Depends(get_db), current_user = Depends(check_permission("read_customers"))):
    db_customer = get_customer_by_id(db, customer_id)
    if db_customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    return db_customer

@router.post("/", response_model=Customer)
def create_customer_endpoint(customer: CustomerCreate, db: Session = Depends(get_db), current_user = Depends(check_permission("create_customers"))):
    db_customer = get_customer_by_email(db, customer.email)
    if db_customer:
        raise HTTPException(status_code=400, detail="Email already registered")
    return create_customer(db, customer)

@router.put("/{customer_id}", response_model=Customer)
def update_customer_endpoint(customer_id: int, customer: CustomerUpdate, db: Session = Depends(get_db), current_user = Depends(check_permission("update_customers"))):
    db_customer = update_customer(db, customer_id, customer)
    if db_customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    return db_customer

@router.delete("/{customer_id}")
def delete_customer_endpoint(customer_id: int, db: Session = Depends(get_db), current_user = Depends(check_permission("delete_customers"))):
    success = delete_customer(db, customer_id)
    if not success:
        raise HTTPException(status_code=404, detail="Customer not found")
    return {"message": "Customer deleted"}