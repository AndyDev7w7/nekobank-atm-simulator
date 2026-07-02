from __future__ import annotations

from sqlite3 import Connection, Row

from fastapi import HTTPException

from backend.database import get_connection
from backend.services.account_service import (
    account_to_public,
    ensure_account_active,
    get_account_by_id,
    get_account_by_number,
)


def validate_amount(amount: int) -> None:
    if isinstance(amount, bool) or not isinstance(amount, int):
        raise HTTPException(status_code=400, detail="El monto debe ser un numero entero.")
    if amount <= 0:
        raise HTTPException(status_code=400, detail="El monto debe ser mayor que cero.")


def create_transaction(
    conn: Connection,
    *,
    account_id: int,
    target_account_id: int | None,
    transaction_type: str,
    amount: int,
    previous_balance: int,
    new_balance: int,
    description: str | None,
) -> int:
    cursor = conn.execute(
        """
        INSERT INTO transactions (
            account_id,
            target_account_id,
            type,
            amount,
            previous_balance,
            new_balance,
            description
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            account_id,
            target_account_id,
            transaction_type,
            amount,
            previous_balance,
            new_balance,
            description,
        ),
    )
    return int(cursor.lastrowid)


def transaction_to_dict(transaction: Row) -> dict:
    return {
        "id": transaction["id"],
        "account_id": transaction["account_id"],
        "target_account_id": transaction["target_account_id"],
        "type": transaction["type"],
        "amount": transaction["amount"],
        "previous_balance": transaction["previous_balance"],
        "new_balance": transaction["new_balance"],
        "description": transaction["description"],
        "created_at": transaction["created_at"],
    }


def get_transactions_for_account(account_id: int, limit: int = 50) -> list[dict]:
    limit = max(1, min(limit, 100))
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT *
            FROM transactions
            WHERE account_id = ?
            ORDER BY datetime(created_at) DESC, id DESC
            LIMIT ?
            """,
            (account_id, limit),
        ).fetchall()
        return [transaction_to_dict(row) for row in rows]


def get_receipt(transaction_id: int, account_id: int | None = None) -> dict:
    with get_connection() as conn:
        query = "SELECT * FROM transactions WHERE id = ?"
        params: tuple[int, ...] = (transaction_id,)
        if account_id is not None:
            query += " AND account_id = ?"
            params = (transaction_id, account_id)

        transaction = conn.execute(query, params).fetchone()
        if transaction is None:
            raise HTTPException(status_code=404, detail="Recibo no encontrado.")

        account = get_account_by_id(transaction["account_id"], conn)
        target = (
            get_account_by_id(transaction["target_account_id"], conn)
            if transaction["target_account_id"]
            else None
        )

    source_account = account["account_number"]
    destination_account = target["account_number"] if target else None

    if transaction["type"] == "transfer_in":
        source_account = target["account_number"] if target else None
        destination_account = account["account_number"]

    messages = {
        "deposit": "Deposito completado correctamente.",
        "withdrawal": "Retiro completado correctamente.",
        "transfer_out": "Transferencia enviada correctamente.",
        "transfer_in": "Transferencia recibida correctamente.",
    }

    return {
        "transaction_id": transaction["id"],
        "type": transaction["type"],
        "source_account": source_account,
        "destination_account": destination_account,
        "amount": transaction["amount"],
        "previous_balance": transaction["previous_balance"],
        "new_balance": transaction["new_balance"],
        "description": transaction["description"],
        "created_at": transaction["created_at"],
        "message": messages.get(transaction["type"], "Transaccion registrada."),
    }


def deposit(account_id: int, amount: int, description: str | None = None) -> dict:
    validate_amount(amount)
    conn = get_connection()
    try:
        conn.execute("BEGIN IMMEDIATE")
        account = get_account_by_id(account_id, conn)
        ensure_account_active(account)
        previous_balance = int(account["balance"])
        new_balance = previous_balance + amount

        conn.execute(
            "UPDATE accounts SET balance = ? WHERE id = ?",
            (new_balance, account_id),
        )
        transaction_id = create_transaction(
            conn,
            account_id=account_id,
            target_account_id=None,
            transaction_type="deposit",
            amount=amount,
            previous_balance=previous_balance,
            new_balance=new_balance,
            description=description or "Deposito en NekoBank ATM.",
        )
        conn.commit()
        return {
            "message": "Deposito completado. Polar esta vigilando.",
            "account": account_to_public(get_account_by_id(account_id, conn)),
            "receipt": get_receipt(transaction_id),
        }
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def withdraw(account_id: int, amount: int, description: str | None = None) -> dict:
    validate_amount(amount)
    conn = get_connection()
    try:
        conn.execute("BEGIN IMMEDIATE")
        account = get_account_by_id(account_id, conn)
        ensure_account_active(account)
        previous_balance = int(account["balance"])
        if amount > previous_balance:
            raise HTTPException(
                status_code=400,
                detail="Fondos insuficientes. El banco felino no aprueba magia negra.",
            )

        new_balance = previous_balance - amount
        conn.execute(
            "UPDATE accounts SET balance = ? WHERE id = ?",
            (new_balance, account_id),
        )
        transaction_id = create_transaction(
            conn,
            account_id=account_id,
            target_account_id=None,
            transaction_type="withdrawal",
            amount=amount,
            previous_balance=previous_balance,
            new_balance=new_balance,
            description=description or "Retiro en NekoBank ATM.",
        )
        conn.commit()
        return {
            "message": "Retiro completado correctamente.",
            "account": account_to_public(get_account_by_id(account_id, conn)),
            "receipt": get_receipt(transaction_id),
        }
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def transfer(
    source_account_id: int,
    target_account_number: str,
    amount: int,
    description: str | None = None,
) -> dict:
    validate_amount(amount)
    conn = get_connection()
    try:
        conn.execute("BEGIN IMMEDIATE")
        source = get_account_by_id(source_account_id, conn)
        ensure_account_active(source)
        target = get_account_by_number(target_account_number, conn)
        if target is None:
            raise HTTPException(status_code=404, detail="La cuenta destino no existe.")
        ensure_account_active(target, target=True)
        if source["id"] == target["id"]:
            raise HTTPException(status_code=400, detail="No puedes transferirte a ti mismo.")

        source_previous = int(source["balance"])
        target_previous = int(target["balance"])
        if amount > source_previous:
            raise HTTPException(
                status_code=400,
                detail="Fondos insuficientes para realizar la transferencia.",
            )

        source_new = source_previous - amount
        target_new = target_previous + amount

        conn.execute(
            "UPDATE accounts SET balance = ? WHERE id = ?",
            (source_new, source["id"]),
        )
        conn.execute(
            "UPDATE accounts SET balance = ? WHERE id = ?",
            (target_new, target["id"]),
        )

        transfer_out_id = create_transaction(
            conn,
            account_id=source["id"],
            target_account_id=target["id"],
            transaction_type="transfer_out",
            amount=amount,
            previous_balance=source_previous,
            new_balance=source_new,
            description=description or f"Transferencia enviada a {target['account_number']}.",
        )
        create_transaction(
            conn,
            account_id=target["id"],
            target_account_id=source["id"],
            transaction_type="transfer_in",
            amount=amount,
            previous_balance=target_previous,
            new_balance=target_new,
            description=description or f"Transferencia recibida de {source['account_number']}.",
        )
        conn.commit()
        return {
            "message": "Transferencia completada. Polar esta vigilando.",
            "account": account_to_public(get_account_by_id(source["id"], conn)),
            "receipt": get_receipt(transfer_out_id),
        }
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
