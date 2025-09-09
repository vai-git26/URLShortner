from pydantic import BaseModel, EmailStr, AnyUrl, Field
from typing import Optional, List
from datetime import datetime

# Auth
class RegisterIn(BaseModel):
    email: EmailStr
    password: str

class LoginIn(BaseModel):
    email: EmailStr
    password: str

class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"

# URLs
class ShortenIn(BaseModel):
    original_url: AnyUrl
    expiry_days: Optional[int] = Field(default=7, ge=1, le=365)

class UrlItem(BaseModel):
    id: str
    original_url: AnyUrl
    short_code: str
    short_url: str
    click_count: int
    created_at: datetime
    expires_at: Optional[datetime]

class UrlListOut(BaseModel):
    urls: List[UrlItem]

class Message(BaseModel):
    detail: str


class ForgotPasswordIn(BaseModel):
    email: EmailStr


class ResetPasswordIn(BaseModel):
    token: str
    new_password: str