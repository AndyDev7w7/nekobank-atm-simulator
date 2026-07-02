from __future__ import annotations

from fastapi import APIRouter, Depends, Query

from backend.routes.auth import get_current_account
from backend.services.transaction_service import get_receipt, get_transactions_for_account


router = APIRouter(prefix="/api", tags=["transactions"])


@router.get("/transactions")
def transactions(
    limit: int = Query(default=50, ge=1, le=100),
    account=Depends(get_current_account),
) -> dict:
    return {"transactions": get_transactions_for_account(account["id"], limit)}


@router.get("/receipt/{transaction_id}")
def receipt(transaction_id: int, account=Depends(get_current_account)) -> dict:
    return {"receipt": get_receipt(transaction_id, account["id"])}
