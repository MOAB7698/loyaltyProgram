from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database.database import get_db
from services.points_transaction_service import *
from schemas.points_transaction_schemas import *
from .dependencies import get_current_active_user, check_permission
from typing import List

router = APIRouter(prefix="/points", tags=["points"])

@router.get("/", response_model=List[PointsTransaction])
def read_points_transactions(customer_id: int = None, skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user = Depends(check_permission("read_points"))):
    transactions = get_points_transactions(db, customer_id=customer_id, skip=skip, limit=limit)
    return transactions

@router.get("/{transaction_id}", response_model=PointsTransaction)
def read_points_transaction(transaction_id: int, db: Session = Depends(get_db), current_user = Depends(check_permission("read_points"))):
    db_transaction = get_points_transaction_by_id(db, transaction_id)
    if db_transaction is None:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return db_transaction

@router.post("/", response_model=PointsTransaction)
def create_points_transaction_endpoint(transaction: PointsTransactionCreate, db: Session = Depends(get_db), current_user = Depends(check_permission("read_points"))):
    return create_points_transaction(db, transaction)

@router.put("/{transaction_id}", response_model=PointsTransaction)
def update_points_transaction_endpoint(transaction_id: int, transaction: PointsTransactionUpdate, db: Session = Depends(get_db), current_user = Depends(check_permission("read_points"))):
    db_transaction = update_points_transaction(db, transaction_id, transaction)
    if db_transaction is None:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return db_transaction

@router.delete("/{transaction_id}")
def delete_points_transaction_endpoint(transaction_id: int, db: Session = Depends(get_db), current_user = Depends(check_permission("read_points"))):
    success = delete_points_transaction(db, transaction_id)
    if not success:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return {"message": "Transaction deleted"}