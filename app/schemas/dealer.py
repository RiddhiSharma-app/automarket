from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class DealerBrief(BaseModel):
    id: int
    name: str
    city: Optional[str]
    rating: Optional[float]

    class Config:
        orm_mode = True


class DealerOut(BaseModel):
    id: int
    name: str
    slug: Optional[str]
    email: str
    phone: Optional[str]
    address: Optional[str]
    city: Optional[str]
    postcode: Optional[str]
    rating: Optional[float]
    is_active: bool
    created_at: Optional[datetime]

    class Config:
        orm_mode = True
