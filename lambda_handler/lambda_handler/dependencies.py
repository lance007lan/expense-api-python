from fastapi import HTTPException, Request
from pydantic import EmailStr, TypeAdapter

_email_adapter: TypeAdapter = TypeAdapter(EmailStr)


async def get_account_email(request: Request) -> EmailStr:
    event = request.scope.get("aws.event", {})
    claims = event.get("requestContext", {}).get("authorizer", {}).get("jwt", {}).get("claims", {})
    email = claims.get("email")
    if not email:
        raise HTTPException(status_code=401, detail="Token is missing an email claim")
    return _email_adapter.validate_python(email)
