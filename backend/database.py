from __future__ import annotations

import os
import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DB_PATH = BASE_DIR / "data" / "nekobank.db"


def get_db_path() -> Path:
    configured = os.getenv("NEKOBANK_DB_PATH")
    return Path(configured).expanduser().resolve() if configured else DEFAULT_DB_PATH


def get_connection() -> sqlite3.Connection:
    db_path = get_db_path()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path, timeout=30, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS accounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                account_number TEXT NOT NULL UNIQUE,
                owner_name TEXT NOT NULL,
                pin_hash TEXT NOT NULL,
                balance INTEGER NOT NULL DEFAULT 0 CHECK (balance >= 0),
                failed_attempts INTEGER NOT NULL DEFAULT 0 CHECK (failed_attempts >= 0),
                is_blocked INTEGER NOT NULL DEFAULT 0 CHECK (is_blocked IN (0, 1)),
                daily_withdraw_limit INTEGER NOT NULL DEFAULT 2000000 CHECK (daily_withdraw_limit > 0),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                account_id INTEGER NOT NULL,
                target_account_id INTEGER,
                type TEXT NOT NULL CHECK (
                    type IN ('deposit', 'withdrawal', 'transfer_out', 'transfer_in')
                ),
                amount INTEGER NOT NULL CHECK (amount > 0),
                previous_balance INTEGER NOT NULL CHECK (previous_balance >= 0),
                new_balance INTEGER NOT NULL CHECK (new_balance >= 0),
                description TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (account_id) REFERENCES accounts(id),
                FOREIGN KEY (target_account_id) REFERENCES accounts(id)
            );

            CREATE INDEX IF NOT EXISTS idx_transactions_account_created
                ON transactions(account_id, created_at DESC, id DESC);

            CREATE TRIGGER IF NOT EXISTS trg_accounts_updated_at
            AFTER UPDATE ON accounts
            FOR EACH ROW
            BEGIN
                UPDATE accounts SET updated_at = CURRENT_TIMESTAMP WHERE id = OLD.id;
            END;
            """
        )
