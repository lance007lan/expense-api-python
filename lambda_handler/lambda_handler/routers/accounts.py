from fastapi import APIRouter, HTTPException

from lambda_handler.repositories.accounts import AccountRepository
from lambda_handler.repositories.exceptions import AlreadyExists
from lambda_handler.schemas.accounts import AccountCreate

router = APIRouter(prefix="/accounts", tags=["accounts"])


@router.post("", status_code=201)
async def create_account(account: AccountCreate) -> dict[str, str]:
    try:
        AccountRepository.create(
            account.email, account.settings.currency, account.settings.full_name
        )
    except AlreadyExists as e:
        raise HTTPException(status_code=409, detail="Account already exists") from e
    return {"status": "ok"}
