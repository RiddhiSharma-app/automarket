import pytest
from pydantic import ValidationError

from app.schemas.lead import LeadStatusUpdate
from app.schemas.listing import ListingCreate
from tests.helpers import listing_payload


def test_listing_create_normalises_postcode():
    listing = ListingCreate(**listing_payload(postcode="  ls1 4dy "))
    assert listing.postcode == "LS1 4DY"


def test_listing_create_rejects_zero_price():
    with pytest.raises(ValidationError):
        ListingCreate(**listing_payload(price=0))


def test_listing_create_rejects_negative_mileage():
    with pytest.raises(ValidationError):
        ListingCreate(**listing_payload(mileage=-10))


def test_lead_status_must_be_known():
    with pytest.raises(ValidationError):
        LeadStatusUpdate(status="archived")
