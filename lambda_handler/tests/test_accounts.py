import boto3
import pytest
from fastapi.testclient import TestClient
from lambda_handler.db import get_table
from lambda_handler.main import app
from moto import mock_aws

client = TestClient(app)


@pytest.fixture(autouse=True)
def dynamodb_table(monkeypatch):
    monkeypatch.setenv("TABLE_NAME", "test-table")
    monkeypatch.setenv("AWS_DEFAULT_REGION", "us-east-1")
    with mock_aws():
        boto3.client("dynamodb", region_name="us-east-1").create_table(
            TableName="test-table",
            AttributeDefinitions=[
                {"AttributeName": "pk", "AttributeType": "S"},
                {"AttributeName": "sk", "AttributeType": "S"},
            ],
            KeySchema=[
                {"AttributeName": "pk", "KeyType": "HASH"},
                {"AttributeName": "sk", "KeyType": "RANGE"},
            ],
            BillingMode="PAY_PER_REQUEST",
        )
        get_table.cache_clear()
        yield
        get_table.cache_clear()


def test_create_account():
    response = client.post(
        "/accounts",
        json={"email": "user@example.com", "settings": {"currency": "USD"}},
    )
    assert response.status_code == 201
    assert response.json() == {"status": "ok"}

    item = get_table().get_item(
        Key={"pk": "ACCOUNT#user@example.com", "sk": "ACCOUNT#user@example.com"}
    )["Item"]
    assert item["email"] == "user@example.com"
    assert item["currency"] == "USD"
    assert item["full_name"] is None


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
