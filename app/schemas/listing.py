from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, validator

from app.schemas.dealer import DealerBrief

FUEL_TYPES = ["Petrol", "Diesel", "Hybrid", "Plug-in Hybrid", "Electric"]


class ImageOut(BaseModel):
    id: int
    url: str
    position: int

    class Config:
        orm_mode = True


class ListingBase(BaseModel):
    make: str
    model: str
    variant: Optional[str] = None
    year: int
    price: int
    mileage: int
    fuel_type: str
    transmission: str
    body_type: Optional[str] = None
    colour: Optional[str] = None
    city: str
    postcode: str
    description: Optional[str] = None


class ListingCreate(ListingBase):
    title: Optional[str] = None
    image_urls: List[str] = []

    @validator("year")
    def check_year(cls, v):
        if v < 1950 or v > datetime.now().year + 1:
            raise ValueError("year is out of range")
        return v

    @validator("price")
    def price_must_be_positive(cls, v):
        if v <= 0:
            raise ValueError("price must be greater than zero")
        return v

    @validator("mileage")
    def mileage_not_negative(cls, v):
        if v < 0:
            raise ValueError("mileage cannot be negative")
        return v

    @validator("postcode")
    def normalise_postcode(cls, v):
        return v.strip().upper()

    @validator("make", "model")
    def strip_whitespace(cls, v):
        return v.strip()


class ListingUpdate(BaseModel):
    price: Optional[int]
    mileage: Optional[int]
    description: Optional[str]
    colour: Optional[str]
    status: Optional[str]

    @validator("status")
    def valid_status(cls, v):
        if v is not None and v not in ("active", "sold", "withdrawn"):
            raise ValueError("invalid status")
        return v


class ListingOut(ListingBase):
    id: int
    dealer_id: int
    title: str
    status: str
    views: int
    created_at: datetime
    updated_at: Optional[datetime]
    dealer: DealerBrief
    images: List[ImageOut] = []

    class Config:
        orm_mode = True


class ListingSummary(BaseModel):
    id: int
    title: str
    make: str
    model: str
    year: int
    price: int
    mileage: Optional[int]
    fuel_type: Optional[str]
    transmission: Optional[str]
    city: Optional[str]
    created_at: datetime
    dealer: DealerBrief
    images: List[ImageOut] = []

    class Config:
        orm_mode = True


class SearchResponse(BaseModel):
    total: int
    page: int
    page_size: int
    results: List[ListingSummary]


class PriceHistoryOut(BaseModel):
    price: int
    changed_at: datetime

    class Config:
        orm_mode = True
