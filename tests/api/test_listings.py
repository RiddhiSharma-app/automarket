import time
from datetime import datetime

from tests.helpers import listing_payload

created = {}


def test_create_listing(client, dealer_account):
    payload = listing_payload(
        image_urls=[
            "https://cdn.automarket.co.uk/test/golf-1.jpg",
            "https://cdn.automarket.co.uk/test/golf-2.jpg",
        ]
    )
    r = client.post("/api/v1/listings/", json=payload, headers=dealer_account["headers"])
    assert r.status_code == 201, r.text
    body = r.json()
    assert body["title"] == "2020 Volkswagen Golf Life"
    assert body["postcode"] == "M1 1AA"
    assert body["status"] == "active"
    assert len(body["images"]) == 2
    assert body["dealer"]["id"] == dealer_account["dealer_id"]
    created["id"] = body["id"]


def test_create_listing_requires_auth(client):
    r = client.post("/api/v1/listings/", json=listing_payload())
    assert r.status_code == 401


def test_create_listing_rejects_bad_year(client, dealer_account):
    r = client.post(
        "/api/v1/listings/", json=listing_payload(year=1890), headers=dealer_account["headers"]
    )
    assert r.status_code == 422


def test_get_listing_increments_views(client):
    r = client.get(f"/api/v1/listings/{created['id']}")
    assert r.status_code == 200
    assert r.json()["views"] == 1


def test_update_listing_price(client, dealer_account):
    time.sleep(1)
    r = client.patch(
        f"/api/v1/listings/{created['id']}",
        json={"price": 17495},
        headers=dealer_account["headers"],
    )
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["price"] == 17495
    assert datetime.fromisoformat(body["updated_at"]) > datetime.fromisoformat(body["created_at"])


def test_price_history_after_update(client):
    r = client.get(f"/api/v1/listings/{created['id']}/price-history")
    assert r.status_code == 200
    prices = [h["price"] for h in r.json()]
    assert prices == [18995, 17495]


def test_withdraw_listing(client, dealer_account):
    r = client.delete(f"/api/v1/listings/{created['id']}", headers=dealer_account["headers"])
    assert r.status_code == 204
    r = client.get(f"/api/v1/listings/{created['id']}")
    assert r.json()["status"] == "withdrawn"


def test_get_missing_listing(client):
    r = client.get("/api/v1/listings/99999999")
    assert r.status_code == 404
