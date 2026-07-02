from sqlalchemy.orm import Session
from backend.models import Account, Transaction
from backend.services.account_service import get_account_by_number
from fastapi import HTTPException
import datetime

def create_deposit(db: Session, account: Account, amount: float) -> Transaction:
    if amount <= 0:
        raise HTTPException(status_code=400, detail="Deposit amount must be greater than zero.")
    
    previous_balance = account.balance
    account.balance += amount

    transaction = Transaction(
        account_id=account.id,
        type="deposit",
        amount=amount,
        previous_balance=previous_balance,
        new_balance=account.balance,
        description="Deposit to account"
    )
    db.add(transaction)
    db.commit()
    db.refresh(transaction)
    return transaction

def create_withdrawal(db: Session, account: Account, amount: float) -> Transaction:
    if amount <= 0:
        raise HTTPException(status_code=400, detail="Withdrawal amount must be greater than zero.")
    
    if account.balance < amount:
        raise HTTPException(status_code=400, detail="Insufficient funds. The feline bank does not approve black magic.")
    
    # We could add daily limit checks here
    
    previous_balance = account.balance
    account.balance -= amount

    transaction = Transaction(
        account_id=account.id,
        type="withdrawal",
        amount=amount,
        previous_balance=previous_balance,
        new_balance=account.balance,
        description="Withdrawal from account"
    )
    db.add(transaction)
    db.commit()
    db.refresh(transaction)
    return transaction

def create_transfer(db: Session, sender: Account, target_account_number: str, amount: float) -> Transaction:
    if amount <= 0:
        raise HTTPException(status_code=400, detail="Transfer amount must be greater than zero.")
    
    if sender.account_number == target_account_number:
        raise HTTPException(status_code=400, detail="Cannot transfer to the same account.")
    
    target_account = get_account_by_number(db, target_account_number)
    if not target_account:
        raise HTTPException(status_code=404, detail="Target account does not exist.")
    
    if sender.balance < amount:
        raise HTTPException(status_code=400, detail="Insufficient funds for transfer.")
    
    # Perform transfer in a single transaction
    sender_prev_balance = sender.balance
    sender.balance -= amount
    
    target_prev_balance = target_account.balance
    target_account.balance += amount

    # Transaction record for sender
    tx_out = Transaction(
        account_id=sender.id,
        target_account_id=target_account.id,
        type="transfer_out",
        amount=amount,
        previous_balance=sender_prev_balance,
        new_balance=sender.balance,
        description=f"Transfer to {target_account.owner_name}"
    )
    
    # Transaction record for receiver
    tx_in = Transaction(
        account_id=target_account.id,
        target_account_id=sender.id,
        type="transfer_in",
        amount=amount,
        previous_balance=target_prev_balance,
        new_balance=target_account.balance,
        description=f"Transfer from {sender.owner_name}"
    )

    db.add(tx_out)
    db.add(tx_in)
    db.commit()
    db.refresh(tx_out)
    return tx_out

def get_transactions_for_account(db: Session, account_id: int):
    return db.query(Transaction).filter(Transaction.account_id == account_id).order_by(Transaction.created_at.desc()).all()

def get_transaction_by_id_and_account(db: Session, tx_id: int, account_id: int):
    return db.query(Transaction).filter(Transaction.id == tx_id, Transaction.account_id == account_id).first()
