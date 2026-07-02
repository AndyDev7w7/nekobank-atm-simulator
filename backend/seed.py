from __future__ import annotations

from backend.database import get_connection
from backend.security import hash_pin


DEMO_ACCOUNTS = [
    ("100001", "Aiden Dor", "1234", 2_500_000),
    ("100002", "Fetuccini Guardian", "2222", 900_000),
    ("100003", "Polar Sentinel", "3333", 1_200_000),
    ("100004", "Aiko System", "4444", 5_000_000),
]


def seed_demo_accounts() -> None:
    """Create demo accounts only when missing.

    This seed is intentionally idempotent: it does not duplicate accounts,
    reset balances, unblock accounts, or remove transaction history.
    """
    with get_connection() as conn:
        for account_number, owner_name, pin, balance in DEMO_ACCOUNTS:
            existing = conn.execute(
                "SELECT id FROM accounts WHERE account_number = ?",
                (account_number,),
            ).fetchone()
            if existing:
                continue

            conn.execute(
                """
                INSERT INTO accounts (
                    account_number,
                    owner_name,
                    pin_hash,
                    balance,
                    failed_attempts,
                    is_blocked,
                    daily_withdraw_limit
                )
                VALUES (?, ?, ?, ?, 0, 0, ?)
                """,
                (
                    account_number,
                    owner_name,
                    hash_pin(pin),
                    balance,
                    2_000_000,
                ),
            )
