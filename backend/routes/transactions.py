from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from backend.database import get_db
from backend.schemas import TransactionBase, TransferRequest, TransactionResponse, ReceiptResponse
from backend.routes.banking import get_current_user_account
from backend.services.transaction_service import (
    create_deposit,
    create_withdrawal,
    create_transfer,
    get_transactions_for_account,
    get_transaction_by_id_and_account
)
from backend.services.account_service import get_account_by_id

router = APIRouter(prefix="/api", tags=["transactions"])

@router.post("/deposit", response_model=TransactionResponse)
def deposit(req: TransactionBase, account = Depends(get_current_user_account), db: Session = Depends(get_db)):
    tx = create_deposit(db, account, req.amount)
    return tx

@router.post("/withdraw", response_model=TransactionResponse)
def withdraw(req: TransactionBase, account = Depends(get_current_user_account), db: Session = Depends(get_db)):
    tx = create_withdrawal(db, account, req.amount)
    return tx

@router.post("/transfer", response_model=TransactionResponse)
def transfer(req: TransferRequest, account = Depends(get_current_user_account), db: Session = Depends(get_db)):
    tx = create_transfer(db, account, req.target_account_number, req.amount)
    return tx

@router.get("/transactions", response_model=List[TransactionResponse])
def get_transactions(account = Depends(get_current_user_account), db: Session = Depends(get_db)):
    txs = get_transactions_for_account(db, account.id)
    return txs

@router.get("/receipt/{transaction_id}", response_model=ReceiptResponse)
def get_receipt(transaction_id: int, account = Depends(get_current_user_account), db: Session = Depends(get_db)):
    tx = get_transaction_by_id_and_account(db, transaction_id, account.id)
    if not tx:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    target_account_number = None
    if tx.target_account_id:
        target_account = get_account_by_id(db, tx.target_account_id)
        if target_account:
            target_account_number = target_account.account_number

    response = ReceiptResponse(
        id=tx.id,
        account_id=tx.account_id,
        target_account_id=tx.target_account_id,
        type=tx.type,
        amount=tx.amount,
        previous_balance=tx.previous_balance,
        new_balance=tx.new_balance,
        description=tx.description,
        created_at=tx.created_at,
        account_number=account.account_number,
        target_account_number=target_account_number
    )
    return response
