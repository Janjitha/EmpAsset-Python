from common import security
from common.exceptions import ResourceNotFoundException, UnauthorizedException, ValidationException
from models import AssetStatus, Role, ServiceStatus
from models.allocation_model import AllocationModel
from models.asset_model import AssetModel
from models.service_request_model import ServiceRequestModel
from models.user_model import UserModel

class ServiceRequestController:

    def __init__(self):
        self.model = ServiceRequestModel()
        self.asset_model = AssetModel()
        self.user_model = UserModel()
        self.allocation_model = AllocationModel()

    def raise_request(self, token, allocation_id: int, issue_type: str, issue_description: str):
        payload = security.require_role(token, Role.EMPLOYEE)
        allocation = self.allocation_model.get_by_id(allocation_id)
        if not allocation:
            raise ResourceNotFoundException(f"Allocation with id {allocation_id} not found.")
        employee = self.user_model.get_by_username(payload["sub"])
        if allocation["employee_id"] != employee["id"]:
            raise UnauthorizedException("You can only raise service requests for assets allocated to you.")
        if allocation["returned"]:
            raise ValidationException("This asset has already been returned; it can't have a service request raised against it.")
        if not issue_description:
            raise ValidationException("Issue description is required.")
        asset_id = allocation["asset_id"]
        request_id = self.model.create(employee["id"], asset_id, issue_type, issue_description)
        self.asset_model.update_status(asset_id, AssetStatus.UNDER_SERVICE.value)
        return self.model.get_by_id(request_id)

    def list_all_requests(self, token):
        security.require_role(token, Role.ADMIN)
        return self.model.list_all()

    def list_my_requests(self, token):
        payload = security.require_role(token, Role.EMPLOYEE)
        employee = self.user_model.get_by_username(payload["sub"])
        return self.model.list_by_employee(employee["id"])

    def update_status(self, token, request_id: int, status):
        security.require_role(token, Role.ADMIN)
        request = self.model.get_by_id(request_id)
        if not request:
            raise ResourceNotFoundException(f"Service request with id {request_id} not found.")
        status_value = status.value if hasattr(status, "value") else status
        self.model.update_status(request_id, status_value)
        if status_value == ServiceStatus.RESOLVED.value:
            self.asset_model.update_status(request["asset_id"], AssetStatus.AVAILABLE.value)
        return self.model.get_by_id(request_id)

    def dashboard_counts(self):
        return {"open_service_requests": self.model.count_open()}