from __future__ import annotations


def test_login_correct(client):
    response = client.post(
        "/api/auth/login",
        json={"account_number": "100001", "pin": "1234"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["token"]
    assert payload["account"]["account_number"] == "100001"
    assert payload["account"]["is_blocked"] is False


def test_login_incorrect(client):
    response = client.post(
        "/api/auth/login",
        json={"account_number": "100001", "pin": "0000"},
    )

    assert response.status_code == 401
    assert "PIN incorrecto" in response.json()["detail"]


def test_account_locks_after_three_failed_pin_attempts(client):
    for attempt in range(1, 4):
        response = client.post(
            "/api/auth/login",
            json={"account_number": "100002", "pin": "9999"},
        )
        expected_status = 423 if attempt == 3 else 401
        assert response.status_code == expected_status

    response = client.post(
        "/api/auth/login",
        json={"account_number": "100002", "pin": "2222"},
    )
    assert response.status_code == 423
    assert "bloqueada" in response.json()["detail"].lower()
