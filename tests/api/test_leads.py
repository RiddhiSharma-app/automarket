import pytest

from app.core.db import SessionLocal
from app.models import Dealer
from tests.helpers import make_listing

state = {}


@pytest.fixture(scope="module")
def lead_listing_id(dealer_account):
    session = SessionLocal()
    dealer = session.query(Dealer).get(dealer_account["dealer_id"])
    listing = make_listing(session, dealer, make="Skoda", model="Octavia", price=14250)
    listing_id = listing.id
    session.close()
    return listing_id


def test_create_lead_anonymous(client, lead_listing_id, dealer_account):
    r = client.post(
        "/api/v1/leads/",
        json={
            "listing_id": lead_listing_id,
            "name": "Tom Harris",
            "email": "tom.harris@automarket-test.co.uk",
            "phone": "07700 900123",
            "message": "Is this still available?",
        },
    )
    assert r.status_code == 201, r.text
    body = r.json()
    assert body["status"] == "new"
    assert body["dealer_id"] == dealer_account["dealer_id"]
    assert body["user_id"] is None
    state["lead_id"] = body["id"]


def test_create_lead_as_logged_in_buyer(client, lead_listing_id):
    login = client.post(
        "/api/v1/auth/token",
        data={"username": "jane.buyer@automarket-test.co.uk", "password": "s3cretpass!"},
    )
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    me = client.get("/api/v1/auth/me", headers=headers).json()

    r = client.post(
        "/api/v1/leads/",
        json={
            "listing_id": lead_listing_id,
            "name": "Jane Buyer",
            "email": "jane.buyer@automarket-test.co.uk",
            "message": "Can I book a test drive?",
        },
        headers=headers,
    )
    assert r.status_code == 201, r.text
    assert r.json()["user_id"] == me["id"]


def test_create_lead_invalid_email(client, lead_listing_id):
    r = client.post(
        "/api/v1/leads/",
        json={"listing_id": lead_listing_id, "name": "Bob", "email": "not-an-email"},
    )
    assert r.status_code == 422


def test_create_lead_unknown_listing(client):
    r = client.post(
        "/api/v1/leads/",
        json={"listing_id": 99999999, "name": "Bob", "email": "bob@automarket-test.co.uk"},
    )
    assert r.status_code == 404


def test_dealer_sees_leads(client, dealer_account, lead_listing_id):
    r = client.get("/api/v1/leads/", headers=dealer_account["headers"])
    assert r.status_code == 200
    leads = [l for l in r.json() if l["listing_id"] == lead_listing_id]
    assert len(leads) == 2


def test_update_lead_status(client, dealer_account):
    r = client.patch(
        f"/api/v1/leads/{state['lead_id']}",
        json={"status": "contacted"},
        headers=dealer_account["headers"],
    )
    assert r.status_code == 200
    assert r.json()["status"] == "contacted"
