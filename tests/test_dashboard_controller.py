import pytest
from common.exceptions import UnauthorizedException
from models.user_model import UserModel
from controllers.allocation_controller import AllocationController
from controllers.asset_controller import AssetController
from controllers.dashboard_controller import DashboardController
dashboard_controller = DashboardController()
asset_controller = AssetController()
allocation_controller = AllocationController()

def test_admin_dashboard_counts(admin_token, employee_user, employee_token):
    asset = asset_controller.create_asset(admin_token, "Laptop X", None, None, None, None, None, None)
    employee = UserModel().get_by_username(employee_user["username"])
    allocation_controller.allocate_asset(admin_token, employee["id"], asset["id"])

    data = dashboard_controller.admin_dashboard(admin_token)
    assert data["total_assets"] == 1
    assert data["allocated"] == 1
    assert data["available"] == 0
    assert data["active_allocations"] == 1
    assert data["total_users"] == 2  # admin + employee

def test_employee_cannot_view_admin_dashboard(employee_token):
    with pytest.raises(UnauthorizedException):
        dashboard_controller.admin_dashboard(employee_token)
