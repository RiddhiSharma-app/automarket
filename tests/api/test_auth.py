JANE = {
    "email": "jane.buyer@automarket-test.co.uk",
    "password": "s3cretpass!",
    "full_name": "Jane Buyer",
}

tokens = {}


def test_register_buyer(client):
    r = client.post("/api/v1/auth/register", json=JANE)
    assert r.status_code == 201, r.text
    body = r.json()
    assert body["email"] == JANE["email"]
    assert body["role"] == "buyer"
    assert "hashed_password" not in body


def test_register_duplicate_email(client):
    r = client.post("/api/v1/auth/register", json=JANE)
    assert r.status_code == 400
    assert r.json()["detail"] == "Email already registered"


def test_login_returns_token(client):
    r = client.post(
        "/api/v1/auth/token",
        data={"username": JANE["email"], "password": JANE["password"]},
    )
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["token_type"] == "bearer"
    tokens["jane"] = body["access_token"]


def test_me(client):
    r = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {tokens['jane']}"})
    assert r.status_code == 200
    assert r.json()["full_name"] == "Jane Buyer"


def test_login_wrong_password(client):
    r = client.post(
        "/api/v1/auth/token",
        data={"username": JANE["email"], "password": "wrong-password"},
    )
    assert r.status_code == 401


def test_register_dealer_requires_dealer_id(client):
    r = client.post(
        "/api/v1/auth/register",
        json={"email": "dealer-no-id@automarket-test.co.uk", "password": "password123", "role": "dealer"},
    )
    assert r.status_code == 400
