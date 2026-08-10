from fastapi import APIRouter, Depends, HTTPException
from pydantic import EmailStr

from lambda_handler.dependencies import get_account_email
from lambda_handler.repositories.accounts import AccountRepository
from lambda_handler.repositories.categories import CategoryRepository
from lambda_handler.repositories.exceptions import AlreadyExists, NotFound
from lambda_handler.schemas.categories import CategoryCreate

router = APIRouter(prefix="/accounts/categories", tags=["categories"])


@router.post("", status_code=201)
async def add_category(
    category: CategoryCreate, email: EmailStr = Depends(get_account_email)
) -> dict[str, str]:
    try:
        AccountRepository.ensure_exists(email)
    except NotFound as e:
        raise HTTPException(status_code=404, detail="Account not found") from e

    try:
        CategoryRepository.create(email, category.name)
    except AlreadyExists as e:
        raise HTTPException(status_code=409, detail="Category already exists") from e
    return {"status": "ok"}


@router.delete("/{name}")
async def remove_category(
    name: str, email: EmailStr = Depends(get_account_email)
) -> dict[str, str]:
    try:
        CategoryRepository.delete(email, name)
    except NotFound as e:
        raise HTTPException(status_code=404, detail="Category not found") from e
    return {"status": "ok"}
