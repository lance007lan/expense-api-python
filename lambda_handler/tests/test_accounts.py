from fastapi.testclient import TestClient
from lambda_handler.main import app

client = TestClient(app)


def test_create_account():
    response = client.post(
        "/accounts",
        json={"email": "user@example.com", "settings": {"currency": "USD"}},
    )
    assert response.status_code == 201
    assert response.json() == {"status": "ok"}


def test_create_account_requires_currency():
    response = client.post(
        "/accounts",
        json={"email": "user@example.com", "settings": {}},
    )
    assert response.status_code == 422


def test_create_account_rejects_invalid_email():
    response = client.post(
        "/accounts",
        json={"email": "not-an-email", "settings": {"currency": "USD"}},
    )
    assert response.status_code == 422
