import pytest
from common.exceptions import UnauthorizedException, ValidationException
from models import AssetStatus
from models.user_model import UserModel
from controllers.allocation_controller import AllocationController
from controllers.asset_controller import AssetController
allocation_controller = AllocationController()
asset_controller = AssetController()

def test_admin_can_allocate_available_asset(admin_token, employee_user, employee_token):
    asset = asset_controller.create_asset(admin_token, "Laptop A", None, None, None, None, None, None)
    employee = UserModel().get_by_username(employee_user["username"])
    allocation = allocation_controller.allocate_asset(admin_token, employee["id"], asset["id"])
    assert allocation["asset_id"] == asset["id"]
    assert allocation["employee_id"] == employee["id"]
    updated_asset = asset_controller.get_asset(admin_token, asset["id"])
    assert updated_asset["asset_status"] == AssetStatus.ALLOCATED.value

def test_cannot_allocate_already_allocated_asset(admin_token, employee_user):
    asset = asset_controller.create_asset(admin_token, "Laptop B", None, None, None, None, None, None)
    employee = UserModel().get_by_username(employee_user["username"])
    allocation_controller.allocate_asset(admin_token, employee["id"], asset["id"])
    with pytest.raises(ValidationException):
        allocation_controller.allocate_asset(admin_token, employee["id"], asset["id"])

def test_employee_cannot_return_someone_elses_allocation(admin_token, employee_user):
    asset = asset_controller.create_asset(admin_token, "Laptop D", None, None, None, None, None, None)
    employee = UserModel().get_by_username(employee_user["username"])
    allocation = allocation_controller.allocate_asset(admin_token, employee["id"], asset["id"])

    # a different employee tries to return it
    from common import security
    other_token = security.generate_token("someone_else", "EMPLOYEE")
    UserModel().create("someone_else", security.hash_password("Pass@123"), "EMPLOYEE")

    with pytest.raises(UnauthorizedException):
        allocation_controller.return_asset(other_token, allocation["id"])
