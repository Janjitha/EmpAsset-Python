import pytest
from common.exceptions import UnauthorizedException
from controllers.auth_controller import AuthController

def test_login_success(admin_user):
    result = AuthController().login(admin_user["username"], admin_user["password"])
    assert result["username"] == "admin"
    assert result["role"] == "ADMIN"
    assert result["token"]

def test_login_wrong_password_raises(admin_user):
    with pytest.raises(UnauthorizedException):
        AuthController().login(admin_user["username"], "WrongPassword")

def test_forgot_password_resets_and_allows_new_login(admin_user):
    auth_controller = AuthController()
    auth_controller.forgot_password(admin_user["username"], "NewPass@456")
    result = auth_controller.login(admin_user["username"], "NewPass@456")
    assert result["username"] == admin_user["username"]
    with pytest.raises(UnauthorizedException):
        auth_controller.login(admin_user["username"], admin_user["password"])
