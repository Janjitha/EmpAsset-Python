import pytest

from common import security
from common.exceptions import UnauthorizedException
from models import AssetStatus, ServiceStatus
from models.user_model import UserModel
from controllers.allocation_controller import AllocationController
from controllers.asset_controller import AssetController
from controllers.service_request_controller import ServiceRequestController

service_request_controller = ServiceRequestController()
allocation_controller = AllocationController()
asset_controller = AssetController()
user_model = UserModel()

def _employee_id(employee_token):
    payload = security.decode_token(employee_token)
    return user_model.get_by_username(payload["sub"])["id"]

def test_employee_can_raise_service_request(admin_token, employee_token):
    asset = asset_controller.create_asset(admin_token, "Printer A", None, None, None, None, None, None)
    allocation = allocation_controller.allocate_asset(admin_token, _employee_id(employee_token), asset["id"])
    request = service_request_controller.raise_request(
        employee_token, allocation["id"], "Hardware", "Paper jam every print"
    )
    assert request["service_status"] == ServiceStatus.OPEN.value
    assert request["asset_name"] == asset["asset_name"]
    updated_asset = asset_controller.get_asset(admin_token, asset["id"])
    assert updated_asset["asset_status"] == AssetStatus.UNDER_SERVICE.value

def test_employee_cannot_raise_request_for_someone_elses_allocation(admin_token, employee_token, other_employee_token):
    asset = asset_controller.create_asset(admin_token, "Printer B", None, None, None, None, None, None)
    allocation = allocation_controller.allocate_asset(admin_token, _employee_id(employee_token), asset["id"])
    with pytest.raises(UnauthorizedException):
        service_request_controller.raise_request(
            other_employee_token, allocation["id"], "Hardware", "Not mine, but trying anyway"
        )

def test_admin_can_update_status_to_resolved_frees_asset(admin_token, employee_token):
    asset = asset_controller.create_asset(admin_token, "Printer C", None, None, None, None, None, None)
    allocation = allocation_controller.allocate_asset(admin_token, _employee_id(employee_token), asset["id"])
    request = service_request_controller.raise_request(
        employee_token, allocation["id"], "Hardware", "Broken tray"
    )
    updated = service_request_controller.update_status(
        admin_token, request["id"], ServiceStatus.RESOLVED
    )
    assert updated["service_status"] == ServiceStatus.RESOLVED.value
    refreshed_asset = asset_controller.get_asset(admin_token, asset["id"])
    assert refreshed_asset["asset_status"] == AssetStatus.AVAILABLE.value