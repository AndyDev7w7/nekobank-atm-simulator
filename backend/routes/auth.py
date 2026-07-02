from __future__ import annotations

from fastapi import APIRouter, Depends, Header, HTTPException

from backend.schemas import LoginRequest, MessageResponse
from backend.security import generate_session_token
from backend.services.account_service import (
    account_to_public,
    authenticate_account,
    ensure_account_active,
    get_account_by_id,
)


router = APIRouter(prefix="/api/auth", tags=["auth"])
SESSIONS: dict[str, int] = {}


def get_current_account(authorization: str | None = Header(default=None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Sesion requerida.")

    token = authorization.removeprefix("Bearer ").strip()
    account_id = SESSIONS.get(token)
    if account_id is None:
        raise HTTPException(status_code=401, detail="Sesion expirada o invalida.")

    account = get_account_by_id(account_id)
    if account is None:
        SESSIONS.pop(token, None)
        raise HTTPException(status_code=401, detail="Sesion invalida.")

    ensure_account_active(account)
    return account


@router.post("/login")
def login(payload: LoginRequest) -> dict:
    account = authenticate_account(payload.account_number, payload.pin)
    token = generate_session_token()
    SESSIONS[token] = account["id"]
    return {
        "message": "Bienvenido a NekoBank.",
        "token": token,
        "token_type": "bearer",
        "account": account_to_public(account),
    }


@router.post("/logout", response_model=MessageResponse)
def logout(
    account=Depends(get_current_account),
    authorization: str | None = Header(default=None),
) -> MessageResponse:
    if authorization:
        SESSIONS.pop(authorization.removeprefix("Bearer ").strip(), None)
    return MessageResponse(message=f"Sesion cerrada para {account['owner_name']}.")
