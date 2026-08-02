from fastapi.testclient import TestClient
from lambda_handler.main import app
from lambda_handler.models.account import AccountModel

client = TestClient(app)


def test_create_account():
    response = client.post(
        "/v1/accounts",
        json={"email": "user@example.com", "settings": {"currency": "USD"}},
    )
    assert response.status_code == 201
    assert response.json() == {"status": "ok"}

    item = AccountModel.get(
        AccountModel.key_for("user@example.com"), AccountModel.key_for("user@example.com")
    )
    assert item.email == "user@example.com"
    assert item.currency == "USD"
    assert item.full_name is None


def test_create_account_rejects_duplicate_email():
    payload = {"email": "user@example.com", "settings": {"currency": "USD"}}
    first = client.post("/v1/accounts", json=payload)
    assert first.status_code == 201

    second = client.post("/v1/accounts", json=payload)
    assert second.status_code == 409
    assert second.json() == {"error": {"code": "http_error", "message": "Account already exists"}}


def test_create_account_requires_currency():
    response = client.post(
        "/v1/accounts",
        json={"email": "user@example.com", "settings": {}},
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"


def test_create_account_rejects_invalid_email():
    response = client.post(
        "/v1/accounts",
        json={"email": "not-an-email", "settings": {"currency": "USD"}},
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"
