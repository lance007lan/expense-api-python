from fastapi import APIRouter, HTTPException
from pynamodb.exceptions import PutError

from lambda_handler.models.account import AccountModel
from lambda_handler.schemas.accounts import AccountCreate

router = APIRouter(prefix="/accounts", tags=["accounts"])


@router.post("", status_code=201)
async def create_account(account: AccountCreate) -> dict[str, str]:
    account_key = AccountModel.key_for(account.email)
    try:
        AccountModel(
            pk=account_key,
            sk=account_key,
            email=account.email,
            currency=account.settings.currency,
            full_name=account.settings.full_name,
        ).save(AccountModel.pk.does_not_exist())
    except PutError as e:
        if e.cause_response_code == "ConditionalCheckFailedException":
            raise HTTPException(status_code=409, detail="Account already exists") from e
        raise
    return {"status": "ok"}
