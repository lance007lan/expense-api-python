from pynamodb.exceptions import DeleteError, DoesNotExist, PutError

from lambda_handler.models.category import CategoryModel
from lambda_handler.repositories.exceptions import AlreadyExists, NotFound


class CategoryRepository:
    @staticmethod
    def create(email: str, name: str) -> None:
        try:
            CategoryModel(
                pk=CategoryModel.pk_for(email),
                sk=CategoryModel.sk_for(name),
                name=name,
            ).save(CategoryModel.pk.does_not_exist())
        except PutError as e:
            if e.cause_response_code == "ConditionalCheckFailedException":
                raise AlreadyExists(name) from e
            raise

    @staticmethod
    def delete(email: str, name: str) -> None:
        try:
            CategoryModel(pk=CategoryModel.pk_for(email), sk=CategoryModel.sk_for(name)).delete(
                CategoryModel.pk.exists()
            )
        except DeleteError as e:
            if e.cause_response_code == "ConditionalCheckFailedException":
                raise NotFound(name) from e
            raise

    @staticmethod
    def ensure_exists(email: str, name: str) -> None:
        try:
            CategoryModel.get(CategoryModel.pk_for(email), CategoryModel.sk_for(name))
        except DoesNotExist as e:
            raise NotFound(name) from e
