from fastapi import APIRouter, Depends, HTTPException
from pydantic import EmailStr

from lambda_handler.dependencies import get_account_email
from lambda_handler.repositories.accounts import AccountRepository
from lambda_handler.repositories.categories import CategoryRepository
from lambda_handler.repositories.exceptions import NotFound
from lambda_handler.repositories.expenses import ExpenseRepository
from lambda_handler.schemas.expenses import ExpenseCreate

router = APIRouter(prefix="/accounts/expenses", tags=["expenses"])


@router.post("", status_code=201)
async def add_expense(
    expense: ExpenseCreate, email: EmailStr = Depends(get_account_email)
) -> dict[str, str]:
    try:
        AccountRepository.ensure_exists(email)
    except NotFound as e:
        raise HTTPException(status_code=404, detail="Account not found") from e

    try:
        CategoryRepository.ensure_exists(email, expense.category)
    except NotFound as e:
        raise HTTPException(status_code=404, detail="Category not found") from e

    ExpenseRepository.create(
        email,
        str(expense.amount),
        expense.date.isoformat(),
        expense.category,
        expense.description,
    )
    return {"status": "ok"}
