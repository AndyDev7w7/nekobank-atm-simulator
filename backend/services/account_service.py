from __future__ import annotations

from sqlite3 import Connection, Row

from fastapi import HTTPException

from backend.database import get_connection
from backend.models import bool_from_db
from backend.security import verify_pin


MAX_FAILED_ATTEMPTS = 3


def account_to_public(account: Row) -> dict:
    return {
        "id": account["id"],
        "account_number": account["account_number"],
        "owner_name": account["owner_name"],
        "balance": account["balance"],
        "failed_attempts": account["failed_attempts"],
        "is_blocked": bool_from_db(account["is_blocked"]),
        "daily_withdraw_limit": account["daily_withdraw_limit"],
        "created_at": account["created_at"],
        "updated_at": account["updated_at"],
    }


def get_account_by_id(account_id: int, conn: Connection | None = None) -> Row | None:
    owns_connection = conn is None
    active_conn = conn or get_connection()
    try:
        return active_conn.execute(
            "SELECT * FROM accounts WHERE id = ?",
            (account_id,),
        ).fetchone()
    finally:
        if owns_connection:
            active_conn.close()


def get_account_by_number(account_number: str, conn: Connection | None = None) -> Row | None:
    owns_connection = conn is None
    active_conn = conn or get_connection()
    try:
        return active_conn.execute(
            "SELECT * FROM accounts WHERE account_number = ?",
            (account_number.strip(),),
        ).fetchone()
    finally:
        if owns_connection:
            active_conn.close()


def ensure_account_active(account: Row, *, target: bool = False) -> None:
    if bool_from_db(account["is_blocked"]):
        label = "destino " if target else ""
        raise HTTPException(
            status_code=423,
            detail=f"La cuenta {label}esta bloqueada por seguridad.",
        )


def authenticate_account(account_number: str, pin: str) -> Row:
    conn = get_connection()
    try:
        account = get_account_by_number(account_number, conn)
        if account is None:
            raise HTTPException(
                status_code=401,
                detail="Numero de cuenta o PIN incorrecto.",
            )

        if bool_from_db(account["is_blocked"]):
            raise HTTPException(
                status_code=423,
                detail="Cuenta bloqueada por seguridad.",
            )

        if not verify_pin(pin, account["pin_hash"]):
            failed_attempts = int(account["failed_attempts"]) + 1
            is_blocked = failed_attempts >= MAX_FAILED_ATTEMPTS
            conn.execute(
                """
                UPDATE accounts
                SET failed_attempts = ?, is_blocked = ?
                WHERE id = ?
                """,
                (failed_attempts, int(is_blocked), account["id"]),
            )
            conn.commit()

            if is_blocked:
                raise HTTPException(
                    status_code=423,
                    detail="Cuenta bloqueada por seguridad tras 3 intentos fallidos.",
                )

            attempts_left = MAX_FAILED_ATTEMPTS - failed_attempts
            raise HTTPException(
                status_code=401,
                detail=f"PIN incorrecto. Intentos restantes: {attempts_left}.",
            )

        conn.execute(
            "UPDATE accounts SET failed_attempts = 0 WHERE id = ?",
            (account["id"],),
        )
        conn.commit()
        return get_account_by_id(account["id"], conn)
    finally:
        conn.close()
