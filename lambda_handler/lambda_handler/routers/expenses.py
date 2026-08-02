import uuid

from fastapi import APIRouter, Depends, HTTPException
from pydantic import EmailStr
from pynamodb.exceptions import DoesNotExist

from lambda_handler.dependencies import get_account_email
from lambda_handler.models.account import AccountModel
from lambda_handler.models.category import CategoryModel
from lambda_handler.models.expense import ExpenseModel
from lambda_handler.schemas.expenses import ExpenseCreate

router = APIRouter(prefix="/accounts/expenses", tags=["expenses"])


@router.post("", status_code=201)
async def add_expense(
    expense: ExpenseCreate, email: EmailStr = Depends(get_account_email)
) -> dict[str, str]:
    account_key = AccountModel.key_for(email)
    try:
        AccountModel.get(account_key, account_key)
    except DoesNotExist as e:
        raise HTTPException(status_code=404, detail="Account not found") from e

    try:
        CategoryModel.get(CategoryModel.pk_for(email), CategoryModel.sk_for(expense.category))
    except DoesNotExist as e:
        raise HTTPException(status_code=404, detail="Category not found") from e

    expense_id = str(uuid.uuid4())
    ExpenseModel(
        pk=ExpenseModel.pk_for(email),
        sk=ExpenseModel.sk_for(expense_id),
        amount=str(expense.amount),
        date=expense.date.isoformat(),
        category=expense.category,
        description=expense.description,
    ).save()
    return {"status": "ok"}
