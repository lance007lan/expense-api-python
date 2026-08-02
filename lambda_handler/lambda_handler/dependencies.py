from fastapi import Header
from pydantic import EmailStr


async def get_account_email(x_account_email: EmailStr = Header()) -> EmailStr:
    return x_account_email
