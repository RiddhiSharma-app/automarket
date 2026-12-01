from datetime import timedelta

import jwt
import pytest

from app.core.security import (
    create_access_token,
    decode_access_token,
    get_password_hash,
    verify_password,
)


def test_password_hash_roundtrip():
    hashed = get_password_hash("correct horse battery")
    assert hashed != "correct horse battery"
    assert verify_password("correct horse battery", hashed)


def test_wrong_password_fails():
    hashed = get_password_hash("password123")
    assert not verify_password("password124", hashed)


def test_token_roundtrip():
    token = create_access_token(42)
    assert decode_access_token(token)["sub"] == "42"


def test_expired_token_rejected():
    token = create_access_token(42, expires_delta=timedelta(minutes=-5))
    with pytest.raises(jwt.ExpiredSignatureError):
        decode_access_token(token)
