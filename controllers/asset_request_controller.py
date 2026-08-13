from common import security
from common.decorators import log_action
from common.exceptions import ResourceNotFoundException, ValidationException
from models import AssetStatus, RequestStatus, Role
from models.asset_model import AssetModel
from models.asset_request_model import AssetRequestModel
from models.user_model import UserModel
from controllers.allocation_controller import AllocationController

class AssetRequestController:
    def __init__(self):
        self.model = AssetRequestModel()
        self.asset_model = AssetModel()
        self.user_model = UserModel()
        self.allocation_controller = AllocationController()

    def raise_request(self, token, asset_id: int, reason: str):
        payload = security.require_role(token, Role.EMPLOYEE)
        asset = self.asset_model.get_by_id(asset_id)
        if not asset:
            raise ResourceNotFoundException(f"Asset with id {asset_id} not found.")
        if asset["asset_status"] != AssetStatus.AVAILABLE.value:
            raise ValidationException(f"Asset '{asset['asset_name']}' is currently not available.")
        if not reason:
            raise ValidationException("A reason for the request is required.")
        employee = self.user_model.get_by_username(payload["sub"])
        request_id = self.model.create(employee["id"], asset_id, reason)
        return self.model.get_by_id(request_id)

    def list_all_requests(self, token):
        security.require_role(token, Role.ADMIN)
        return self.model.list_all()

    def list_my_requests(self, token):
        payload = security.require_role(token, Role.EMPLOYEE)
        employee = self.user_model.get_by_username(payload["sub"])
        return self.model.list_by_employee(employee["id"])

    @log_action("APPROVE_ASSET_REQUEST")
    def approve_request(self, token, request_id: int):
        security.require_role(token, Role.ADMIN)
        request = self.model.get_by_id(request_id)
        if not request:
            raise ResourceNotFoundException(f"Asset request with id {request_id} not found.")
        if request["request_status"] != RequestStatus.PENDING.value:
            raise ValidationException("Only pending requests can be approved.")
        # Delegate to AllocationController to actually hand over the asset.
        self.allocation_controller.allocate_asset(token, request["employee_id"], request["asset_id"])
        self.model.update_status(request_id, RequestStatus.APPROVED.value)
        return self.model.get_by_id(request_id)

    def reject_request(self, token, request_id: int):
        security.require_role(token, Role.ADMIN)
        request = self.model.get_by_id(request_id)
        if not request:
            raise ResourceNotFoundException(f"Asset request with id {request_id} not found.")
        if request["request_status"] != RequestStatus.PENDING.value:
            raise ValidationException("Only pending requests can be rejected.")
        self.model.update_status(request_id, RequestStatus.REJECTED.value)
        return self.model.get_by_id(request_id)

    def dashboard_counts(self):
        return {"pending_asset_requests": self.model.count_pending()}
