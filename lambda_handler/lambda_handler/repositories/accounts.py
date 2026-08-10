from pynamodb.exceptions import DoesNotExist, PutError

from lambda_handler.models.account import AccountModel
from lambda_handler.repositories.exceptions import AlreadyExists, NotFound


class AccountRepository:
    @staticmethod
    def create(email: str, currency: str, full_name: str | None) -> None:
        account_key = AccountModel.key_for(email)
        try:
            AccountModel(
                pk=account_key,
                sk=account_key,
                email=email,
                currency=currency,
                full_name=full_name,
            ).save(AccountModel.pk.does_not_exist())
        except PutError as e:
            if e.cause_response_code == "ConditionalCheckFailedException":
                raise AlreadyExists(email) from e
            raise

    @staticmethod
    def ensure_exists(email: str) -> None:
        account_key = AccountModel.key_for(email)
        try:
            AccountModel.get(account_key, account_key)
        except DoesNotExist as e:
            raise NotFound(email) from e
