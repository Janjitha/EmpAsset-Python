from common import security
from common.decorators import log_action
from common.exceptions import ResourceNotFoundException, UnauthorizedException, ValidationException
from models import AssetStatus, Role
from models.allocation_model import AllocationModel
from models.asset_model import AssetModel
from models.user_model import UserModel


class AllocationController:
    # creates objects of model
    def __init__(self):
        self.model = AllocationModel()
        self.asset_model = AssetModel()
        self.user_model = UserModel()
    # this decorator automatically logs
    @log_action("ALLOCATE_ASSET")
    def allocate_asset(self, token, employee_id: int, asset_id: int):
        security.require_role(token, Role.ADMIN)
        employee = self.user_model.get_by_id(employee_id)
        if not employee:
            raise ResourceNotFoundException(f"User with id {employee_id} not found.")
        asset = self.asset_model.get_by_id(asset_id)
        if not asset:
            raise ResourceNotFoundException(f"Asset with id {asset_id} not found.")
        if asset["asset_status"] != AssetStatus.AVAILABLE.value:
            raise ValidationException(
                f"Asset '{asset['asset_name']}' is not available (status: {asset['asset_status']})."
            )
        allocation_id = self.model.create(employee_id, asset_id)
        self.asset_model.update_status(asset_id, AssetStatus.ALLOCATED.value)
        return self.model.get_by_id(allocation_id)

    def return_asset(self, token, allocation_id: int):
        payload = security.require_role(token, Role.ADMIN, Role.EMPLOYEE)
        allocation = self.model.get_by_id(allocation_id)
        if not allocation:
            raise ResourceNotFoundException(f"Allocation with id {allocation_id} not found.")
        if payload["role"] == Role.EMPLOYEE.value:
            employee = self.user_model.get_by_username(payload["sub"])
            if employee["id"] != allocation["employee_id"]:
                raise UnauthorizedException("You can only return assets allocated to you.")
        if allocation["returned"]:
            raise ValidationException("This allocation has already been returned.")
        self.model.mark_returned(allocation_id)
        self.asset_model.update_status(allocation["asset_id"], AssetStatus.AVAILABLE.value)
        return self.model.get_by_id(allocation_id)

    def list_allocations(self, token):
        security.require_role(token, Role.ADMIN)
        return self.model.list_all()

    def list_my_allocations(self, token):
        payload = security.require_role(token)
        employee = self.user_model.get_by_username(payload["sub"])
        return self.model.list_by_employee(employee["id"], active_only=True)

    def dashboard_counts(self):
        return {"active_allocations": self.model.count_active()}
