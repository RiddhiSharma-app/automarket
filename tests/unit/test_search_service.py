import uuid

from app.services.search_service import ListingSearch
from tests.helpers import make_dealer, make_listing


def test_search_excludes_inactive(db):
    dealer = make_dealer(db)
    make = "Unitmake" + uuid.uuid4().hex[:6]
    make_listing(db, dealer, make=make)
    make_listing(db, dealer, make=make, status="sold")

    total, results = ListingSearch(db).search(make=make)
    assert total == 1
    assert results[0].status == "active"


def test_search_model_partial_match(db):
    dealer = make_dealer(db)
    make = "Unitmake" + uuid.uuid4().hex[:6]
    make_listing(db, dealer, make=make, model="Range Rover Evoque")
    make_listing(db, dealer, make=make, model="Discovery Sport")

    total, results = ListingSearch(db).search(make=make, model="evoque")
    assert total == 1
    assert results[0].model == "Range Rover Evoque"
