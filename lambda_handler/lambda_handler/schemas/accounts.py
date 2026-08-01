from pydantic import BaseModel, EmailStr


class AccountSettings(BaseModel):
    currency: str
    full_name: str | None = None


class AccountCreate(BaseModel):
    email: EmailStr
    settings: AccountSettings
