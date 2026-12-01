from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, constr


class UserCreate(BaseModel):
    email: EmailStr
    password: constr(min_length=8)
    full_name: Optional[str] = None
    role: str = "buyer"
    dealer_id: Optional[int] = None


class UserOut(BaseModel):
    id: int
    email: str
    full_name: Optional[str]
    role: str
    dealer_id: Optional[int]
    is_active: bool
    created_at: Optional[datetime]

    class Config:
        orm_mode = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    email: str
    password: str
