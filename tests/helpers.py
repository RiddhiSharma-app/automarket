import uuid

from app.core.security import create_access_token
from app.models import Dealer, Listing, User


def make_dealer(db, name=None, city="Manchester"):
    suffix = uuid.uuid4().hex[:8]
    dealer = Dealer(
        name=name or f"Test Motors {suffix}",
        slug=f"test-motors-{suffix}",
        email=f"sales-{suffix}@automarket-test.co.uk",
        phone="0161 496 0000",
        address="1 Test Street",
        city=city,
        postcode="M1 1AA",
        rating=4.5,
        is_active=True,
    )
    db.add(dealer)
    db.commit()
    db.refresh(dealer)
    return dealer


def make_listing(db, dealer, **overrides):
    data = dict(
        make="Ford",
        model="Focus",
        variant="Zetec",
        year=2019,
        price=12995,
        mileage=34000,
        fuel_type="Petrol",
        transmission="Manual",
        body_type="Hatchback",
        colour="Blue",
        city=dealer.city,
        postcode=dealer.postcode,
        description="Test listing",
        status="active",
    )
    data.update(overrides)
    if "title" not in data:
        data["title"] = f"{data['year']} {data['make']} {data['model']}"
    listing = Listing(dealer_id=dealer.id, **data)
    db.add(listing)
    db.commit()
    db.refresh(listing)
    return listing


def make_user(db, email=None, role="buyer", dealer_id=None, hashed_password="not-a-real-hash"):
    user = User(
        email=email or f"user-{uuid.uuid4().hex[:8]}@automarket-test.co.uk",
        hashed_password=hashed_password,
        full_name="Test User",
        role=role,
        dealer_id=dealer_id,
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def auth_headers(user):
    return {"Authorization": f"Bearer {create_access_token(user.id)}"}


def listing_payload(**overrides):
    payload = {
        "make": "Volkswagen",
        "model": "Golf",
        "variant": "Life",
        "year": 2020,
        "price": 18995,
        "mileage": 21000,
        "fuel_type": "Petrol",
        "transmission": "Manual",
        "body_type": "Hatchback",
        "colour": "Grey",
        "city": "Manchester",
        "postcode": "m1 1aa",
        "description": "Lovely example, full VW service history.",
        "image_urls": [],
    }
    payload.update(overrides)
    return payload
