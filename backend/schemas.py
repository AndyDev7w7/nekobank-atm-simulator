from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class LoginRequest(BaseModel):
    account_number: str
    pin: str

class AccountInfo(BaseModel):
    account_number: str
    owner_name: str
    balance: float
    is_blocked: bool

class TransactionBase(BaseModel):
    amount: float = Field(gt=0, description="The amount must be greater than zero")

class TransactionResponse(BaseModel):
    id: int
    account_id: int
    target_account_id: Optional[int]
    type: str
    amount: float
    previous_balance: float
    new_balance: float
    description: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

class TransferRequest(TransactionBase):
    target_account_number: str

class ReceiptResponse(TransactionResponse):
    account_number: str
    target_account_number: Optional[str]
