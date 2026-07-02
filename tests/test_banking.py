from __future__ import annotations

from tests.conftest import auth_headers, login


def test_valid_deposit_updates_balance_and_returns_receipt(client):
    token = login(client)

    response = client.post(
        "/api/deposit",
        headers=auth_headers(token),
        json={"amount": 100000, "description": "Deposito pytest"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["account"]["balance"] == 2600000
    assert payload["receipt"]["type"] == "deposit"
    assert payload["receipt"]["previous_balance"] == 2500000
    assert payload["receipt"]["new_balance"] == 2600000


def test_invalid_deposit_is_rejected(client):
    token = login(client)

    response = client.post(
        "/api/deposit",
        headers=auth_headers(token),
        json={"amount": 0},
    )

    assert response.status_code == 400
    assert "mayor que cero" in response.json()["detail"]


def test_valid_withdrawal_updates_balance(client):
    token = login(client)

    response = client.post(
        "/api/withdraw",
        headers=auth_headers(token),
        json={"amount": 50000, "description": "Retiro pytest"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["account"]["balance"] == 2450000
    assert payload["receipt"]["type"] == "withdrawal"


def test_withdrawal_with_insufficient_funds_is_rejected(client):
    token = login(client)

    response = client.post(
        "/api/withdraw",
        headers=auth_headers(token),
        json={"amount": 999999999},
    )

    assert response.status_code == 400
    assert "Fondos insuficientes" in response.json()["detail"]


def test_valid_transfer_updates_source_balance(client):
    token = login(client)

    response = client.post(
        "/api/transfer",
        headers=auth_headers(token),
        json={
            "target_account_number": "100002",
            "amount": 75000,
            "description": "Transferencia pytest",
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["account"]["balance"] == 2425000
    assert payload["receipt"]["type"] == "transfer_out"
    assert payload["receipt"]["destination_account"] == "100002"


def test_transfer_to_missing_account_is_rejected(client):
    token = login(client)

    response = client.post(
        "/api/transfer",
        headers=auth_headers(token),
        json={"target_account_number": "999999", "amount": 5000},
    )

    assert response.status_code == 404
    assert "destino no existe" in response.json()["detail"]
