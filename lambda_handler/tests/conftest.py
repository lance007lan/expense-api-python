import pytest
from lambda_handler.models.account import AccountModel
from moto import mock_aws


@pytest.fixture(autouse=True)
def dynamodb_table():
    with mock_aws():
        AccountModel.create_table(wait=False)
        yield
