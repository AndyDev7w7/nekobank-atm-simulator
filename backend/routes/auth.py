from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.schemas import LoginRequest
from backend.services.account_service import authenticate_account

router = APIRouter(prefix="/api/auth", tags=["auth"])

@router.post("/login")
def login(login_data: LoginRequest, db: Session = Depends(get_db)):
    account = authenticate_account(db, login_data.account_number, login_data.pin)
    if not account:
        raise HTTPException(status_code=401, detail="Invalid credentials. Aiko raised an eyebrow.")
    
    if account.is_blocked:
        raise HTTPException(status_code=403, detail="Account is blocked due to security reasons.")
    
    # We use a very simple demo token
    token = f"token_{account.account_number}"
    
    return {"message": "Login successful", "token": token}

@router.post("/logout")
def logout():
    return {"message": "Logout successful"}
