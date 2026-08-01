from fastapi import APIRouter

from lambda_handler.db import get_table
from lambda_handler.schemas.accounts import AccountCreate

router = APIRouter(prefix="/accounts", tags=["accounts"])


@router.post("", status_code=201)
async def create_account(account: AccountCreate) -> dict[str, str]:
    account_key = f"ACCOUNT#{account.email}"
    get_table().put_item(
        Item={
            "pk": account_key,
            "sk": account_key,
            "email": account.email,
            "currency": account.settings.currency,
            "full_name": account.settings.full_name,
        }
    )
    return {"status": "ok"}
