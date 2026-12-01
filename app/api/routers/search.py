from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.schemas.listing import SearchResponse
from app.services.search_service import ListingSearch

router = APIRouter(prefix="/search", tags=["search"])


@router.get("", response_model=SearchResponse)
def search_listings(
    make: Optional[str] = None,
    model: Optional[str] = None,
    year_from: Optional[int] = Query(None, ge=1950),
    year_to: Optional[int] = Query(None, le=2100),
    price_min: Optional[int] = Query(None, ge=0),
    price_max: Optional[int] = Query(None, ge=0),
    city: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    searcher = ListingSearch(db)
    total, results = searcher.search(
        make=make,
        model=model,
        year_from=year_from,
        year_to=year_to,
        price_min=price_min,
        price_max=price_max,
        city=city,
        page=page,
        page_size=page_size,
    )
    return {"total": total, "page": page, "page_size": page_size, "results": results}
