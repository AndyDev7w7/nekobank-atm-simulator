from __future__ import annotations

from sqlite3 import Row
from typing import Any


TRANSACTION_TYPES = ("deposit", "withdrawal", "transfer_out", "transfer_in")


def row_to_dict(row: Row | None) -> dict[str, Any] | None:
    return dict(row) if row is not None else None


def bool_from_db(value: int | bool) -> bool:
    return bool(int(value))
