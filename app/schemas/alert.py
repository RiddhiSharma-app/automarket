from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class AlertCreate(BaseModel):
    listing_id: int
    target_price: Optional[int] = None


class AlertOut(BaseModel):
    id: int
    listing_id: int
    target_price: Optional[int]
    last_seen_price: Optional[int]
    is_active: bool
    last_notified_at: Optional[datetime]
    created_at: datetime

    class Config:
        orm_mode = True
