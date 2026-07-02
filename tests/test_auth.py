def test_login_success(client):
    response = client.post("/api/auth/login", json={"account_number": "100001", "pin": "1234"})
    assert response.status_code == 200
    assert "token" in response.json()

def test_login_failure(client):
    response = client.post("/api/auth/login", json={"account_number": "100001", "pin": "0000"})
    assert response.status_code == 401
    assert "Invalid credentials" in response.json()["detail"]

def test_account_lockout(client):
    # Try 3 times
    for _ in range(3):
        client.post("/api/auth/login", json={"account_number": "100001", "pin": "0000"})
    
    # 4th time should be blocked
    response = client.post("/api/auth/login", json={"account_number": "100001", "pin": "1234"})
    assert response.status_code == 403
    assert "blocked" in response.json()["detail"]
