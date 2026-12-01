from app.models import Lead
from tests.helpers import auth_headers, make_dealer, make_listing, make_user


def test_get_dealer(client, dealer_account):
    r = client.get(f"/api/v1/dealers/{dealer_account['dealer_id']}")
    assert r.status_code == 200
    assert r.json()["name"] == "Northern Test Motors"


def test_get_unknown_dealer(client):
    r = client.get("/api/v1/dealers/99999999")
    assert r.status_code == 404


def test_dashboard_requires_auth(client, dealer_account):
    r = client.get(f"/api/v1/dealers/{dealer_account['dealer_id']}/dashboard")
    assert r.status_code == 401


def test_dashboard_forbidden_for_other_dealer(client, db, dealer_account):
    other = make_dealer(db)
    r = client.get(f"/api/v1/dealers/{other.id}/dashboard", headers=dealer_account["headers"])
    assert r.status_code == 403


def test_dashboard_stats(client, db):
    dealer = make_dealer(db, city="Leeds")
    user = make_user(db, role="dealer", dealer_id=dealer.id)
    a = make_listing(db, dealer, price=10000, views=10)
    make_listing(db, dealer, price=20000, views=5, make="BMW", model="3 Series")
    make_listing(db, dealer, price=8000, status="sold")
    db.add(Lead(listing_id=a.id, dealer_id=dealer.id, name="A", email="a@automarket-test.co.uk"))
    db.add(Lead(listing_id=a.id, dealer_id=dealer.id, name="B", email="b@automarket-test.co.uk"))
    db.commit()

    r = client.get(f"/api/v1/dealers/{dealer.id}/dashboard", headers=auth_headers(user))
    assert r.status_code == 200
    stats = r.json()
    assert stats["total_listings"] == 3
    assert stats["active_listings"] == 2
    assert stats["sold_listings"] == 1
    assert stats["average_price"] == 15000
    assert stats["total_views"] == 15
    assert stats["total_leads"] == 2
    assert stats["top_listings"][0]["id"] == a.id
