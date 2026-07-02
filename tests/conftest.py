from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient


PROJECT_ROOT = Path(__file__).resolve().parents[1]
TEST_DB_PATH = PROJECT_ROOT / "backend" / "data" / "test_nekobank.db"

sys.path.insert(0, str(PROJECT_ROOT))
os.environ["NEKOBANK_DB_PATH"] = str(TEST_DB_PATH)

from backend.database import init_db  # noqa: E402
from backend.main import app  # noqa: E402
from backend.routes.auth import SESSIONS  # noqa: E402
from backend.seed import seed_demo_accounts  # noqa: E402


@pytest.fixture()
def client():
    if TEST_DB_PATH.exists():
        TEST_DB_PATH.unlink()
    SESSIONS.clear()
    init_db()
    seed_demo_accounts()
    with TestClient(app) as test_client:
        yield test_client
    SESSIONS.clear()
    if TEST_DB_PATH.exists():
        TEST_DB_PATH.unlink(missing_ok=True)


def login(client, account_number: str = "100001", pin: str = "1234") -> str:
    response = client.post(
        "/api/auth/login",
        json={"account_number": account_number, "pin": pin},
    )
    assert response.status_code == 200, response.text
    return response.json()["token"]


def auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}
