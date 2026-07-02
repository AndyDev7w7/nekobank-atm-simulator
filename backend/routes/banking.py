from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.schemas import AccountInfo
from backend.security import get_current_account_number
from backend.services.account_service import get_account_by_number

router = APIRouter(prefix="/api", tags=["banking"])

def get_current_user_account(account_number: str = Depends(get_current_account_number), db: Session = Depends(get_db)):
    account = get_account_by_number(db, account_number)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    if account.is_blocked:
        raise HTTPException(status_code=403, detail="Account is blocked")
    return account

@router.get("/me", response_model=AccountInfo)
def get_me(account = Depends(get_current_user_account)):
    return account

@router.get("/balance")
def get_balance(account = Depends(get_current_user_account)):
    return {"balance": account.balance}
