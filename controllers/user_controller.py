from common import security
from common.exceptions import DuplicateResourceException, ResourceNotFoundException, ValidationException
from common.validators import validate_password_strength
from models import Role, as_str
from models.allocation_model import AllocationModel
from models.asset_request_model import AssetRequestModel
from models.service_request_model import ServiceRequestModel
from models.user_model import UserModel

class UserController:
    def __init__(self):
        self.model = UserModel()
        self.allocation_model = AllocationModel()
        self.asset_request_model = AssetRequestModel()
        self.service_request_model = ServiceRequestModel()

    def create_user(self, token: str, username: str, password: str, role):
        security.require_role(token, Role.ADMIN)
        if not username or not password:
            raise ValidationException("Username and password are required.")
        validate_password_strength(password)
        if self.model.get_by_username(username):
            raise DuplicateResourceException(f"Username '{username}' already exists.")
        hashed = security.hash_password(password)
        user_id = self.model.create(username, hashed, as_str(role))
        return self.model.get_by_id(user_id)

    def list_users(self, token: str, role=None):
        security.require_role(token, Role.ADMIN)
        return self.model.list_all(as_str(role) if role else None)

    def get_by_id(self, token: str, user_id: int):
        security.require_role(token, Role.ADMIN)
        user = self.model.get_by_id(user_id)
        if not user:
            raise ResourceNotFoundException(f"User with id {user_id} not found.")
        return user

    def delete_user(self, token: str, user_id: int):
        security.require_role(token, Role.ADMIN)
        user = self.model.get_by_id(user_id)
        if not user:
            raise ResourceNotFoundException(f"User with id {user_id} not found.")
        blockers = []
        if allocations := self.allocation_model.list_by_employee(user_id):
            blockers.append(f"{len(allocations)} asset allocation(s)")
        if asset_requests := self.asset_request_model.list_by_employee(user_id):
            blockers.append(f"{len(asset_requests)} asset request(s)")
        if service_requests := self.service_request_model.list_by_employee(user_id):
            blockers.append(f"{len(service_requests)} service request(s)")

        if blockers:
            raise ValidationException(
                f"Cannot delete user '{user['username']}': they still have "
                f"{', '.join(blockers)} on record. Deleting the account would "
                f"destroy that history, so this is blocked. Return any active "
                f"allocations and resolve or clear the requests first if this "
                f"account truly needs to be removed."
            )

        self.model.delete(user_id)
        return True

    def change_own_password(self, token: str, old_password: str, new_password: str):
        payload = security.require_role(token)
        user = self.model.get_by_username(payload["sub"])
        if not user:
            raise ResourceNotFoundException("User not found.")
        if not security.verify_password(old_password, user["password"]):
            raise ValidationException("Current password is incorrect.")
        validate_password_strength(new_password)
        self.model.update_password(user["id"], security.hash_password(new_password))
        return True