def test_admin_login_with_valid_credentials_returns_bearer_token(client, admin_credentials):
    response = client.post("/api/auth/login", json=admin_credentials)

    assert response.status_code == 200
    data = response.json()
    assert data["access_token"]
    assert data["token_type"] == "bearer"


def test_admin_login_with_invalid_password_returns_401(client, admin_credentials):
    response = client.post(
        "/api/auth/login",
        json={**admin_credentials, "password": "wrong-password"},
    )

    assert response.status_code == 401


def test_admin_login_with_invalid_payload_returns_422(client):
    response = client.post("/api/auth/login", json={"username": "admin_test"})

    assert response.status_code == 422
