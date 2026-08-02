from fastapi.testclient import TestClient
from lambda_handler.main import app
from lambda_handler.models.category import CategoryModel

client = TestClient(app)
headers = {"X-Account-Email": "user@example.com"}


def test_add_category():
    response = client.post(
        "/v1/accounts/categories",
        json={"name": "groceries"},
        headers=headers,
    )
    assert response.status_code == 201
    assert response.json() == {"status": "ok"}

    item = CategoryModel.get(
        CategoryModel.pk_for("user@example.com"), CategoryModel.sk_for("groceries")
    )
    assert item.name == "groceries"


def test_add_category_rejects_duplicate_name():
    payload = {"name": "groceries"}
    first = client.post("/v1/accounts/categories", json=payload, headers=headers)
    assert first.status_code == 201

    second = client.post("/v1/accounts/categories", json=payload, headers=headers)
    assert second.status_code == 409
    assert second.json() == {"error": {"code": "http_error", "message": "Category already exists"}}


def test_remove_category():
    client.post("/v1/accounts/categories", json={"name": "groceries"}, headers=headers)

    response = client.delete("/v1/accounts/categories/groceries", headers=headers)
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

    remaining = list(CategoryModel.query(CategoryModel.pk_for("user@example.com")))
    assert remaining == []


def test_remove_category_not_found():
    response = client.delete("/v1/accounts/categories/does-not-exist", headers=headers)
    assert response.status_code == 404
    assert response.json() == {"error": {"code": "http_error", "message": "Category not found"}}


def test_add_category_requires_email_header():
    response = client.post("/v1/accounts/categories", json={"name": "groceries"})
    assert response.status_code == 422
