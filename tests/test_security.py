import pytest
from common import security
from common.exceptions import InvalidTokenException, UnauthorizedException
from models import Role

def test_verify_password_success_and_failure():
    hashed = security.hash_password("Secret@123")
    assert security.verify_password("Secret@123", hashed) is True
    assert security.verify_password("WrongPassword", hashed) is False

def test_generate_and_decode_token_roundtrip():
    token = security.generate_token("alice", Role.ADMIN.value)
    payload = security.decode_token(token)
    assert payload["sub"] == "alice"
    assert payload["role"] == Role.ADMIN.value

def test_decode_token_rejects_garbage_token():
    with pytest.raises(InvalidTokenException):
        security.decode_token("not-a-real-jwt")

def test_require_role_blocks_mismatched_role():
    token = security.generate_token("bob", Role.EMPLOYEE.value)
    with pytest.raises(UnauthorizedException):
        security.require_role(token, Role.ADMIN)
