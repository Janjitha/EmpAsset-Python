import pytest

from common.exceptions import (
    DuplicateResourceException, UnauthorizedException,
)
from models import Role
from controllers.user_controller import UserController

controller = UserController()

def test_admin_can_create_employee(admin_token):
    user = controller.create_user(admin_token, "newemp", "Pass@123", Role.EMPLOYEE)
    assert user["username"] == "newemp"
    assert user["role"] == "EMPLOYEE"

def test_creating_duplicate_username_raises(admin_token):
    controller.create_user(admin_token, "dupe", "Pass@123", Role.EMPLOYEE)
    with pytest.raises(DuplicateResourceException):
        controller.create_user(admin_token, "dupe", "Pass@123", Role.EMPLOYEE)

def test_employee_cannot_create_user(employee_token):
    with pytest.raises(UnauthorizedException):
        controller.create_user(employee_token, "someone", "Pass@123", Role.EMPLOYEE)
