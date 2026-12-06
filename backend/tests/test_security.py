from app.security import (
    create_access_token,
    decode_token,
    hash_password,
    verify_password,
)


def test_hash_and_verify_password():
    password_hash, salt = hash_password("analyst123")
    assert verify_password("analyst123", password_hash, salt)
    assert not verify_password("wrong", password_hash, salt)


def test_hash_is_salted():
    first, salt_a = hash_password("same")
    second, salt_b = hash_password("same")
    assert salt_a != salt_b
    assert first != second


def test_token_round_trip():
    token = create_access_token("analyst", "analyst")
    payload = decode_token(token)
    assert payload["sub"] == "analyst"
    assert payload["role"] == "analyst"
