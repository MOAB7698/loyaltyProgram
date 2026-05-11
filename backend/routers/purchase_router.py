from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database.database import get_db
from services.purchase_service import *
from schemas.purchase_schemas import *
from .dependencies import get_current_active_user, check_permission
from typing import List

router = APIRouter(prefix="/purchases", tags=["purchases"])

@router.get("/", response_model=List[Purchase])
def read_purchases(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user = Depends(check_permission("read_purchases"))):
    purchases = get_purchases(db, skip=skip, limit=limit)
    return purchases

@router.get("/{purchase_id}", response_model=Purchase)
def read_purchase(purchase_id: int, db: Session = Depends(get_db), current_user = Depends(check_permission("read_purchases"))):
    db_purchase = get_purchase_by_id(db, purchase_id)
    if db_purchase is None:
        raise HTTPException(status_code=404, detail="Purchase not found")
    return db_purchase

@router.post("/", response_model=Purchase)
def create_purchase_endpoint(purchase: PurchaseCreate, db: Session = Depends(get_db), current_user = Depends(check_permission("create_purchases"))):
    return create_purchase(db, purchase)

@router.put("/{purchase_id}", response_model=Purchase)
def update_purchase_endpoint(purchase_id: int, purchase: PurchaseUpdate, db: Session = Depends(get_db), current_user = Depends(check_permission("create_purchases"))):
    db_purchase = update_purchase(db, purchase_id, purchase)
    if db_purchase is None:
        raise HTTPException(status_code=404, detail="Purchase not found")
    return db_purchase

@router.delete("/{purchase_id}")
def delete_purchase_endpoint(purchase_id: int, db: Session = Depends(get_db), current_user = Depends(check_permission("create_purchases"))):
    success = delete_purchase(db, purchase_id)
    if not success:
        raise HTTPException(status_code=404, detail="Purchase not found")
    return {"message": "Purchase deleted"}