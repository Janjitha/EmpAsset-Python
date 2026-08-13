import pytest
from common.exceptions import ValidationException
from models import AssetStatus, RequestStatus
from controllers.asset_request_controller import AssetRequestController
from controllers.asset_controller import AssetController
request_controller = AssetRequestController()
asset_controller = AssetController()

def test_employee_can_raise_request(admin_token, employee_token):
    asset = asset_controller.create_asset(admin_token, "Monitor A", None, None, None, None, None, None)
    request = request_controller.raise_request(employee_token, asset["id"], "Need a second monitor")
    assert request["request_status"] == RequestStatus.PENDING.value

def test_admin_approve_allocates_asset(admin_token, employee_token):
    asset = asset_controller.create_asset(admin_token, "Monitor C", None, None, None, None, None, None)
    request = request_controller.raise_request(employee_token, asset["id"], "Need it")
    approved = request_controller.approve_request(admin_token, request["id"])
    assert approved["request_status"] == RequestStatus.APPROVED.value
    refreshed_asset = asset_controller.get_asset(admin_token, asset["id"])
    assert refreshed_asset["asset_status"] == AssetStatus.ALLOCATED.value

def test_cannot_approve_already_processed_request(admin_token, employee_token):
    asset = asset_controller.create_asset(admin_token, "Monitor E", None, None, None, None, None, None)
    request = request_controller.raise_request(employee_token, asset["id"], "Need it")
    request_controller.approve_request(admin_token, request["id"])
    with pytest.raises(ValidationException):
        request_controller.approve_request(admin_token, request["id"])
