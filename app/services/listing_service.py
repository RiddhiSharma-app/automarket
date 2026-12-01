from datetime import datetime

from sqlalchemy.orm import Session

from app.models.listing import Listing
from app.models.listing_image import ListingImage
from app.models.price_history import PriceHistory
from app.schemas.listing import ListingCreate, ListingUpdate
from app.utils import build_listing_title


def get_listing(db: Session, listing_id: int):
    return db.query(Listing).filter(Listing.id == listing_id).first()


def create_listing(db: Session, dealer_id: int, data: ListingCreate) -> Listing:
    fields = data.dict(exclude={"image_urls", "title"})
    title = data.title or build_listing_title(data.year, data.make, data.model, data.variant)

    listing = Listing(dealer_id=dealer_id, title=title, **fields)
    db.add(listing)
    db.flush()

    for idx, url in enumerate(data.image_urls):
        db.add(ListingImage(listing_id=listing.id, url=url, position=idx))

    db.add(PriceHistory(listing_id=listing.id, price=listing.price))
    db.commit()
    db.refresh(listing)
    return listing


def update_listing(db: Session, listing: Listing, data: ListingUpdate) -> Listing:
    values = data.dict(exclude_unset=True)

    if "price" in values and values["price"] is not None and values["price"] != listing.price:
        db.add(PriceHistory(listing_id=listing.id, price=values["price"]))

    for key, value in values.items():
        setattr(listing, key, value)
    listing.updated_at = datetime.utcnow()

    db.commit()
    db.refresh(listing)
    return listing


def withdraw_listing(db: Session, listing: Listing):
    listing.status = "withdrawn"
    listing.updated_at = datetime.utcnow()
    db.commit()


def increment_views(db: Session, listing: Listing):
    listing.views = (listing.views or 0) + 1
    db.commit()
