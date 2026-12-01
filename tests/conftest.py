import os

os.environ["DATABASE_URL"] = os.environ.get(
    "TEST_DATABASE_URL", "postgresql://automarket:automarket@localhost:5432/automarket_test"
)
os.environ.setdefault("CRM_URL", "http://127.0.0.1:9/api/leads")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.core.db import Base, SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402
from tests.helpers import auth_headers, make_dealer, make_user  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def setup_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    engine.dispose()


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture
def db():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture(scope="session")
def dealer_account():
    session = SessionLocal()
    dealer = make_dealer(session, name="Northern Test Motors")
    user = make_user(session, role="dealer", dealer_id=dealer.id)
    account = {
        "dealer_id": dealer.id,
        "user_id": user.id,
        "headers": auth_headers(user),
    }
    session.close()
    return account
