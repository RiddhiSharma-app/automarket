from app.models import PriceAlert, PriceHistory
from app.workers.price_alerts import check_price_alerts
from tests.helpers import make_dealer, make_listing, make_user


def _setup(db, price=15000, target=None):
    dealer = make_dealer(db)
    listing = make_listing(db, dealer, price=price)
    user = make_user(db)
    alert = PriceAlert(
        user_id=user.id,
        listing_id=listing.id,
        last_seen_price=price,
        target_price=target,
        is_active=True,
    )
    db.add(alert)
    db.commit()
    return listing, alert


def _change_price(db, listing, new_price):
    db.add(PriceHistory(listing_id=listing.id, price=new_price))
    listing.price = new_price
    db.commit()


def test_alert_sent_on_price_drop(db):
    listing, alert = _setup(db)
    _change_price(db, listing, 13995)

    check_price_alerts(db)
    db.refresh(alert)
    assert alert.last_notified_at is not None
    assert alert.last_seen_price == 13995


def test_no_alert_when_price_rises(db):
    listing, alert = _setup(db)
    _change_price(db, listing, 15995)

    check_price_alerts(db)
    db.refresh(alert)
    assert alert.last_notified_at is None
    assert alert.last_seen_price == 15995


def test_no_alert_above_target_price(db):
    listing, alert = _setup(db, target=12000)
    _change_price(db, listing, 14495)

    check_price_alerts(db)
    db.refresh(alert)
    assert alert.last_notified_at is None


def test_alert_deactivated_when_listing_sold(db):
    listing, alert = _setup(db)
    listing.status = "sold"
    db.commit()

    check_price_alerts(db)
    db.refresh(alert)
    assert alert.is_active is False
