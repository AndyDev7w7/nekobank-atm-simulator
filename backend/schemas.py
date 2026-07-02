from __future__ import annotations

from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    account_number: str = Field(min_length=3, max_length=20)
    pin: str = Field(min_length=4, max_length=12)


class MoneyOperationRequest(BaseModel):
    amount: int
    description: str | None = Field(default=None, max_length=160)


class TransferRequest(MoneyOperationRequest):
    target_account_number: str = Field(min_length=3, max_length=20)


class MessageResponse(BaseModel):
    message: str
