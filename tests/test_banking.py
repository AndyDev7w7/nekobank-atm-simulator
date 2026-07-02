def test_get_me(client):
    response = client.get("/api/me", headers={"Authorization": "Bearer token_100001"})
    assert response.status_code == 200
    assert response.json()["account_number"] == "100001"
    assert response.json()["balance"] == 2500000.0

def test_get_me_unauthorized(client):
    response = client.get("/api/me")
    assert response.status_code == 401
