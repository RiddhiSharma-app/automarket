import pytest

from app.core.db import SessionLocal
from app.models import Dealer
from tests.helpers import auth_headers, make_listing, make_user

state = {}


@pytest.fixture(scope="module")
def buyer_headers():
    session = SessionLocal()
    user = make_user(session)
    headers = auth_headers(user)
    session.close()
    return headers


@pytest.fixture(scope="module")
def alert_listing_id(dealer_account):
    session = SessionLocal()
    dealer = session.query(Dealer).get(dealer_account["dealer_id"])
    listing = make_listing(session, dealer, make="Kia", model="Sportage", price=21995)
    listing_id = listing.id
    session.close()
    return listing_id


def test_create_alert(client, buyer_headers, alert_listing_id):
    r = client.post(
        "/api/v1/alerts/",
        json={"listing_id": alert_listing_id, "target_price": 19995},
        headers=buyer_headers,
    )
    assert r.status_code == 201, r.text
    body = r.json()
    assert body["last_seen_price"] == 21995
    assert body["is_active"] is True
    state["alert_id"] = body["id"]


def test_create_alert_requires_login(client, alert_listing_id):
    r = client.post("/api/v1/alerts/", json={"listing_id": alert_listing_id})
    assert r.status_code == 401


def test_list_alerts(client, buyer_headers):
    r = client.get("/api/v1/alerts/", headers=buyer_headers)
    assert r.status_code == 200
    assert len(r.json()) == 1


def test_delete_alert(client, buyer_headers):
    r = client.delete(f"/api/v1/alerts/{state['alert_id']}", headers=buyer_headers)
    assert r.status_code == 204
    assert client.get("/api/v1/alerts/", headers=buyer_headers).json() == []
