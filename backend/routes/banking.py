from __future__ import annotations

from fastapi import APIRouter, Depends

from backend.routes.auth import get_current_account
from backend.schemas import MoneyOperationRequest, TransferRequest
from backend.services.account_service import account_to_public
from backend.services.transaction_service import deposit, transfer, withdraw


router = APIRouter(prefix="/api", tags=["banking"])


@router.get("/me")
def me(account=Depends(get_current_account)) -> dict:
    return {"account": account_to_public(account)}


@router.get("/balance")
def balance(account=Depends(get_current_account)) -> dict:
    return {
        "account_number": account["account_number"],
        "balance": account["balance"],
        "currency": "COP",
    }


@router.post("/deposit")
def deposit_money(payload: MoneyOperationRequest, account=Depends(get_current_account)) -> dict:
    return deposit(account["id"], payload.amount, payload.description)


@router.post("/withdraw")
def withdraw_money(payload: MoneyOperationRequest, account=Depends(get_current_account)) -> dict:
    return withdraw(account["id"], payload.amount, payload.description)


@router.post("/transfer")
def transfer_money(payload: TransferRequest, account=Depends(get_current_account)) -> dict:
    return transfer(
        account["id"],
        payload.target_account_number,
        payload.amount,
        payload.description,
    )
