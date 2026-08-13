from common import security
from models import Role
from models.user_model import UserModel
from controllers.allocation_controller import AllocationController
from controllers.asset_controller import AssetController
from controllers.asset_request_controller import AssetRequestController
from controllers.service_request_controller import ServiceRequestController

class DashboardController:
    def __init__(self):
        self.user_model = UserModel()
        self.asset_controller = AssetController()
        self.allocation_controller = AllocationController()
        self.asset_request_controller = AssetRequestController()
        self.service_request_controller = ServiceRequestController()

    def admin_dashboard(self, token):
        security.require_role(token, Role.ADMIN)
        data = {"total_users": len(self.user_model.list_all())}
        data.update(self.asset_controller.dashboard_counts())
        data.update(self.allocation_controller.dashboard_counts())
        data.update(self.asset_request_controller.dashboard_counts())
        data.update(self.service_request_controller.dashboard_counts())
        return data

    def employee_dashboard(self, token):
        payload = security.require_role(token, Role.EMPLOYEE)
        employee = self.user_model.get_by_username(payload["sub"])
        return {
            "my_active_allocations": self.allocation_controller.model.count_active_for_employee(employee["id"]),
            "my_pending_asset_requests": sum(
                1 for r in self.asset_request_controller.model.list_by_employee(employee["id"])
                if r["request_status"] == "PENDING"
            ),
            "my_open_service_requests": sum(
                1 for r in self.service_request_controller.model.list_by_employee(employee["id"])
                if r["service_status"] != "RESOLVED"
            ),
        }
