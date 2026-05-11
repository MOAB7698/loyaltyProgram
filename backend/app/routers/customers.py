from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.schemas import CustomerCreate, CustomerUpdate, Customer
from app.services import CustomerService
from app.core import get_db
from app.core.dependencies import get_current_active_user

router = APIRouter()

@router.post("/", response_model=Customer)
def create_customer(customer: CustomerCreate, db: Session = Depends(get_db), current_user = Depends(get_current_active_user)):
    return CustomerService.create_customer(db, customer, current_user.tenant_id)

@router.get("/", response_model=list[Customer])
def get_customers(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user = Depends(get_current_active_user)):
    return CustomerService.get_customers(db, current_user.tenant_id, skip, limit)

@router.get("/{customer_id}", response_model=Customer)
def get_customer(customer_id: int, db: Session = Depends(get_db), current_user = Depends(get_current_active_user)):
    customer = CustomerService.get_customer_by_id(db, customer_id, current_user.tenant_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer

@router.put("/{customer_id}", response_model=Customer)
def update_customer(customer_id: int, customer: CustomerUpdate, db: Session = Depends(get_db), current_user = Depends(get_current_active_user)):
    updated_customer = CustomerService.update_customer(db, customer_id, customer, current_user.tenant_id)
    if not updated_customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return updated_customer

@router.delete("/{customer_id}")
def delete_customer(customer_id: int, db: Session = Depends(get_db), current_user = Depends(get_current_active_user)):
    deleted_customer = CustomerService.delete_customer(db, customer_id, current_user.tenant_id)
    if not deleted_customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return {"message": "Customer deleted"}