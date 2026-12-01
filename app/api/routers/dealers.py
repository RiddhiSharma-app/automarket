from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.security import get_current_user
from app.schemas.dealer import DealerOut
from app.schemas.listing import ListingSummary
from app.services import dealer_service

router = APIRouter(prefix="/dealers", tags=["dealers"])


@router.get("/", response_model=List[DealerOut])
def list_dealers(
    city: Optional[str] = None, skip: int = 0, limit: int = 50, db: Session = Depends(get_db)
):
    return dealer_service.list_dealers(db, city=city, skip=skip, limit=limit)


@router.get("/{dealer_id}", response_model=DealerOut)
def get_dealer(dealer_id: int, db: Session = Depends(get_db)):
    dealer = dealer_service.get_dealer(db, dealer_id)
    if dealer is None:
        raise HTTPException(status_code=404, detail="Dealer not found")
    return dealer


@router.get("/{dealer_id}/listings", response_model=List[ListingSummary])
async def get_dealer_listings(dealer_id: int, db: Session = Depends(get_db)):
    dealer = dealer_service.get_dealer(db, dealer_id)
    if dealer is None:
        raise HTTPException(status_code=404, detail="Dealer not found")
    return dealer_service.get_dealer_listings(db, dealer_id)


@router.get("/{dealer_id}/dashboard")
def dealer_dashboard(
    dealer_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if current_user.role != "admin" and current_user.dealer_id != dealer_id:
        raise HTTPException(status_code=403, detail="Not allowed to view this dashboard")
    if dealer_service.get_dealer(db, dealer_id) is None:
        raise HTTPException(status_code=404, detail="Dealer not found")
    return dealer_service.get_dashboard_stats(db, dealer_id)
