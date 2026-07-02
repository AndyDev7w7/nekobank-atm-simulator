def test_deposit_valid(client):
    response = client.post("/api/deposit", json={"amount": 50000}, headers={"Authorization": "Bearer token_100001"})
    assert response.status_code == 200
    assert response.json()["new_balance"] == 2550000.0
    assert response.json()["type"] == "deposit"

def test_deposit_invalid(client):
    response = client.post("/api/deposit", json={"amount": -100}, headers={"Authorization": "Bearer token_100001"})
    assert response.status_code == 422 # Pydantic validation

def test_withdraw_valid(client):
    response = client.post("/api/withdraw", json={"amount": 100000}, headers={"Authorization": "Bearer token_100001"})
    assert response.status_code == 200
    assert response.json()["new_balance"] == 2400000.0

def test_withdraw_insufficient_funds(client):
    response = client.post("/api/withdraw", json={"amount": 99999999}, headers={"Authorization": "Bearer token_100001"})
    assert response.status_code == 400
    assert "Insufficient funds" in response.json()["detail"]

def test_transfer_valid(client):
    response = client.post("/api/transfer", json={"amount": 500000, "target_account_number": "100002"}, headers={"Authorization": "Bearer token_100001"})
    assert response.status_code == 200
    assert response.json()["new_balance"] == 2000000.0

def test_transfer_non_existent(client):
    response = client.post("/api/transfer", json={"amount": 500000, "target_account_number": "999999"}, headers={"Authorization": "Bearer token_100001"})
    assert response.status_code == 404

def test_transaction_history(client):
    # Deposit first
    client.post("/api/deposit", json={"amount": 50000}, headers={"Authorization": "Bearer token_100001"})
    # Get history
    response = client.get("/api/transactions", headers={"Authorization": "Bearer token_100001"})
    assert response.status_code == 200
    assert len(response.json()) > 0
    assert response.json()[0]["type"] == "deposit"
