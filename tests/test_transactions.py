from __future__ import annotations

from tests.conftest import auth_headers, login


def test_history_updates_after_operation(client):
    token = login(client)

    deposit_response = client.post(
        "/api/deposit",
        headers=auth_headers(token),
        json={"amount": 100000, "description": "Historial pytest"},
    )
    assert deposit_response.status_code == 200

    history_response = client.get("/api/transactions", headers=auth_headers(token))
    assert history_response.status_code == 200
    transactions = history_response.json()["transactions"]

    assert len(transactions) == 1
    assert transactions[0]["type"] == "deposit"
    assert transactions[0]["amount"] == 100000


def test_receipt_can_be_opened_from_transaction_id(client):
    token = login(client)
    deposit_response = client.post(
        "/api/deposit",
        headers=auth_headers(token),
        json={"amount": 12345},
    )
    transaction_id = deposit_response.json()["receipt"]["transaction_id"]

    receipt_response = client.get(
        f"/api/receipt/{transaction_id}",
        headers=auth_headers(token),
    )

    assert receipt_response.status_code == 200
    receipt = receipt_response.json()["receipt"]
    assert receipt["transaction_id"] == transaction_id
    assert receipt["amount"] == 12345
    assert receipt["source_account"] == "100001"
