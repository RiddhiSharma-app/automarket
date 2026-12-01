from typing import List

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.security import require_dealer
from app.models.price_history import PriceHistory
from app.schemas.listing import ListingCreate, ListingOut, ListingUpdate, PriceHistoryOut
from app.services import listing_service

router = APIRouter(prefix="/listings", tags=["listings"])


def _get_owned_listing(db, listing_id, user):
    listing = listing_service.get_listing(db, listing_id)
    if listing is None:
        raise HTTPException(status_code=404, detail="Listing not found")
    if user.role != "admin" and listing.dealer_id != user.dealer_id:
        raise HTTPException(status_code=403, detail="Not your listing")
    return listing


@router.post("/", response_model=ListingOut, status_code=201)
def create_listing(
    payload: ListingCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_dealer),
):
    if current_user.dealer_id is None:
        raise HTTPException(status_code=400, detail="User is not linked to a dealer")
    return listing_service.create_listing(db, current_user.dealer_id, payload)


@router.get("/{listing_id}", response_model=ListingOut)
def get_listing(listing_id: int, db: Session = Depends(get_db)):
    listing = listing_service.get_listing(db, listing_id)
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")
    listing_service.increment_views(db, listing)
    return listing


@router.patch("/{listing_id}", response_model=ListingOut)
def update_listing(
    listing_id: int,
    payload: ListingUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(require_dealer),
):
    listing = _get_owned_listing(db, listing_id, current_user)
    return listing_service.update_listing(db, listing, payload)


@router.delete("/{listing_id}", status_code=204)
def withdraw_listing(
    listing_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_dealer),
):
    listing = _get_owned_listing(db, listing_id, current_user)
    listing_service.withdraw_listing(db, listing)
    return Response(status_code=204)


@router.get("/{listing_id}/price-history", response_model=List[PriceHistoryOut])
async def get_price_history(listing_id: int, db: Session = Depends(get_db)):
    history = (
        db.query(PriceHistory)
        .filter(PriceHistory.listing_id == listing_id)
        .order_by(PriceHistory.changed_at.asc())
        .all()
    )
    return history
