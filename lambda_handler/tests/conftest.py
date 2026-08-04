import pytest
from lambda_handler.dependencies import get_account_email
from lambda_handler.main import app
from lambda_handler.models.account import AccountModel
from moto import mock_aws

TEST_EMAIL = "user@example.com"


@pytest.fixture(autouse=True)
def dynamodb_table():
    with mock_aws():
        AccountModel.create_table(wait=False)
        yield


@pytest.fixture(autouse=True)
def override_account_email():
    app.dependency_overrides[get_account_email] = lambda: TEST_EMAIL
    yield
    app.dependency_overrides.pop(get_account_email, None)
