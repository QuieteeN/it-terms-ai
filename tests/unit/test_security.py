from datetime import datetime, timedelta, timezone
from jose import jwt
from backend.utils.security import hash_password, verify_password, create_access_token, decode_access_token
from backend.core.config import get_settings

def test_password_hash():
    value = hash_password('SecurePass123!')
    assert value != 'SecurePass123!'
    assert verify_password('SecurePass123!',value)
    assert not verify_password('bad', value)

def test_jwt_roundtrip():
    token = create_access_token(42)
    assert decode_access_token(token) == 42

def test_invalid_jwt():
    import pytest
    with pytest.raises(ValueError): decode_access_token('not.a.jwt')
