from datetime import datetime, timedelta

from app.models import Lead, PriceHistory
from app.services.dealer_service import get_dashboard_stats
from tests.helpers import make_dealer, make_listing


def test_stats_for_empty_dealer(db):
    dealer = make_dealer(db)
    stats = get_dashboard_stats(db, dealer.id)
    assert stats["total_listings"] == 0
    assert stats["average_price"] == 0
    assert stats["conversion_rate"] == 0.0


def test_stats_counts_price_drops(db):
    dealer = make_dealer(db)
    dropped = make_listing(db, dealer, price=9000)
    steady = make_listing(db, dealer, price=12000)
    now = datetime.utcnow()
    db.add_all(
        [
            PriceHistory(listing_id=dropped.id, price=10000, changed_at=now - timedelta(days=10)),
            PriceHistory(listing_id=dropped.id, price=9000, changed_at=now - timedelta(days=2)),
            PriceHistory(listing_id=steady.id, price=12000, changed_at=now - timedelta(days=5)),
        ]
    )
    db.commit()

    stats = get_dashboard_stats(db, dealer.id)
    assert stats["listings_with_price_drops"] == 1
    assert stats["stock_by_make"] == {"Ford": 2}


def test_leads_this_month(db):
    dealer = make_dealer(db)
    listing = make_listing(db, dealer)
    recent = datetime.utcnow() - timedelta(days=3)
    old = datetime.utcnow() - timedelta(days=70)
    for created in (recent, recent, old):
        db.add(
            Lead(
                listing_id=listing.id,
                dealer_id=dealer.id,
                name="Lead",
                email="lead@automarket-test.co.uk",
                created_at=created,
            )
        )
    db.commit()

    stats = get_dashboard_stats(db, dealer.id)
    assert stats["total_leads"] == 3
    assert stats["leads_this_month"] == 2
