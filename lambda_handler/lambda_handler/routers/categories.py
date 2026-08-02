from fastapi import APIRouter, Depends, HTTPException
from pydantic import EmailStr
from pynamodb.exceptions import DeleteError, DoesNotExist, PutError

from lambda_handler.dependencies import get_account_email
from lambda_handler.models.account import AccountModel
from lambda_handler.models.category import CategoryModel
from lambda_handler.schemas.categories import CategoryCreate

router = APIRouter(prefix="/accounts/categories", tags=["categories"])


@router.post("", status_code=201)
async def add_category(
    category: CategoryCreate, email: EmailStr = Depends(get_account_email)
) -> dict[str, str]:
    account_key = AccountModel.key_for(email)
    try:
        AccountModel.get(account_key, account_key)
    except DoesNotExist as e:
        raise HTTPException(status_code=404, detail="Account not found") from e

    try:
        CategoryModel(
            pk=CategoryModel.pk_for(email),
            sk=CategoryModel.sk_for(category.name),
            name=category.name,
        ).save(CategoryModel.pk.does_not_exist())
    except PutError as e:
        if e.cause_response_code == "ConditionalCheckFailedException":
            raise HTTPException(status_code=409, detail="Category already exists") from e
        raise
    return {"status": "ok"}


@router.delete("/{name}")
async def remove_category(
    name: str, email: EmailStr = Depends(get_account_email)
) -> dict[str, str]:
    try:
        CategoryModel(pk=CategoryModel.pk_for(email), sk=CategoryModel.sk_for(name)).delete(
            CategoryModel.pk.exists()
        )
    except DeleteError as e:
        if e.cause_response_code == "ConditionalCheckFailedException":
            raise HTTPException(status_code=404, detail="Category not found") from e
        raise
    return {"status": "ok"}
