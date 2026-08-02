from decimal import Decimal

from fastapi.testclient import TestClient
from lambda_handler.main import app
from lambda_handler.models.expense import ExpenseModel

client = TestClient(app)
headers = {"X-Account-Email": "user@example.com"}


def _create_account_and_category():
    client.post(
        "/v1/accounts",
        json={"email": "user@example.com", "settings": {"currency": "USD"}},
    )
    client.post("/v1/accounts/categories", json={"name": "groceries"}, headers=headers)


def test_add_expense():
    _create_account_and_category()

    response = client.post(
        "/v1/accounts/expenses",
        json={"amount": "12.50", "date": "2026-08-02", "category": "groceries"},
        headers=headers,
    )
    assert response.status_code == 201
    assert response.json() == {"status": "ok"}

    items = list(
        ExpenseModel.query(
            ExpenseModel.pk_for("user@example.com"), ExpenseModel.sk.startswith("EXPENSE#")
        )
    )
    assert len(items) == 1
    assert Decimal(items[0].amount) == Decimal("12.50")
    assert items[0].date == "2026-08-02"
    assert items[0].category == "groceries"
    assert items[0].description is None


def test_add_expense_requires_existing_account():
    response = client.post(
        "/v1/accounts/expenses",
        json={"amount": "12.50", "date": "2026-08-02", "category": "groceries"},
        headers=headers,
    )
    assert response.status_code == 404
    assert response.json() == {"error": {"code": "http_error", "message": "Account not found"}}


def test_add_expense_requires_existing_category():
    client.post(
        "/v1/accounts",
        json={"email": "user@example.com", "settings": {"currency": "USD"}},
    )

    response = client.post(
        "/v1/accounts/expenses",
        json={"amount": "12.50", "date": "2026-08-02", "category": "does-not-exist"},
        headers=headers,
    )
    assert response.status_code == 404
    assert response.json() == {"error": {"code": "http_error", "message": "Category not found"}}


def test_add_expense_requires_email_header():
    response = client.post(
        "/v1/accounts/expenses",
        json={"amount": "12.50", "date": "2026-08-02", "category": "groceries"},
    )
    assert response.status_code == 422
