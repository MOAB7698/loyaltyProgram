from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.schemas import PurchaseCreate, Purchase
from app.services import PurchaseService
from app.core import get_db
from app.core.dependencies import get_current_active_user

router = APIRouter()

@router.post("/", response_model=Purchase)
def create_purchase(purchase: PurchaseCreate, db: Session = Depends(get_db), current_user = Depends(get_current_active_user)):
    return PurchaseService.create_purchase(db, purchase)

@router.get("/{customer_id}", response_model=list[Purchase])
def get_purchases_by_customer(customer_id: int, db: Session = Depends(get_db), current_user = Depends(get_current_active_user)):
    return PurchaseService.get_purchases_by_customer(db, customer_id)