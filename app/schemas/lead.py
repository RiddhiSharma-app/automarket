from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, validator

LEAD_STATUSES = ("new", "contacted", "closed", "won")


class LeadCreate(BaseModel):
    listing_id: int
    name: str
    email: EmailStr
    phone: Optional[str] = None
    message: Optional[str] = None


class LeadOut(BaseModel):
    id: int
    listing_id: int
    dealer_id: int
    user_id: Optional[int]
    name: str
    email: str
    phone: Optional[str]
    message: Optional[str]
    status: str
    crm_ref: Optional[str]
    created_at: datetime

    class Config:
        orm_mode = True


class LeadStatusUpdate(BaseModel):
    status: str

    @validator("status")
    def check_status(cls, v):
        if v not in LEAD_STATUSES:
            raise ValueError("status must be one of: " + ", ".join(LEAD_STATUSES))
        return v
