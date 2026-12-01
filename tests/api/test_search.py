import random
import uuid

from tests.helpers import listing_payload


def _unique_make():
    return "Testmake" + uuid.uuid4().hex[:6]


def _post(client, headers, **kwargs):
    r = client.post("/api/v1/listings/", json=listing_payload(**kwargs), headers=headers)
    assert r.status_code == 201, r.text
    return r.json()


def test_search_by_make_is_case_insensitive(client, dealer_account):
    make = _unique_make()
    _post(client, dealer_account["headers"], make=make, model="Alpha")
    _post(client, dealer_account["headers"], make=make, model="Beta")

    r = client.get("/api/v1/search", params={"make": make.lower()})
    assert r.status_code == 200
    body = r.json()
    assert body["total"] == 2
    for item in body["results"]:
        assert item["make"] == make
        assert item["dealer"]["name"] == "Northern Test Motors"


def test_search_year_range(client, dealer_account):
    make = _unique_make()
    for year in (2012, 2016, 2021):
        _post(client, dealer_account["headers"], make=make, year=year)

    r = client.get("/api/v1/search", params={"make": make, "year_from": 2015, "year_to": 2020})
    body = r.json()
    assert body["total"] == 1
    assert body["results"][0]["year"] == 2016


def test_search_price_range(client, dealer_account):
    make = _unique_make()
    price = random.randint(800, 45000)
    _post(client, dealer_account["headers"], make=make, price=price)

    r = client.get(
        "/api/v1/search", params={"make": make, "price_min": 1000, "price_max": 45000}
    )
    assert r.json()["total"] == 1


def test_search_city_filter(client, dealer_account):
    make = _unique_make()
    _post(client, dealer_account["headers"], make=make, city="Bristol")
    _post(client, dealer_account["headers"], make=make, city="Leeds")

    r = client.get("/api/v1/search", params={"make": make, "city": "bristol"})
    body = r.json()
    assert body["total"] == 1
    assert body["results"][0]["city"] == "Bristol"


def test_search_pagination(client, dealer_account):
    make = _unique_make()
    for i in range(150):
        _post(client, dealer_account["headers"], make=make, model=f"Model{i}")

    r = client.get("/api/v1/search", params={"make": make, "page": 8, "page_size": 20})
    body = r.json()
    assert body["total"] == 150
    assert len(body["results"]) == 10

    first_page = client.get("/api/v1/search", params={"make": make, "page_size": 20}).json()
    assert first_page["results"][0]["model"] == "Model149"
