from fastapi import APIRouter

from lambda_handler.schemas.accounts import AccountCreate

router = APIRouter(prefix="/accounts", tags=["accounts"])


@router.post("", status_code=201)
async def create_account(account: AccountCreate) -> dict[str, str]:
    return {"status": "ok"}
