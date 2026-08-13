from mysql.connector import IntegrityError
from common import security
from common.decorators import log_action
from common.exceptions import ResourceNotFoundException, ValidationException
from models import AssetStatus, Role
from models.asset_model import AssetModel
from models.category_model import CategoryModel

class AssetController:
    def __init__(self):
        self.model = AssetModel()
        self.category_model = CategoryModel()

    @log_action("CREATE_ASSET")
    def create_asset(self, token, asset_name, asset_model, serial_number,
                      manufacturing_date, expiry_date, asset_value, category_id):
        security.require_role(token, Role.ADMIN)
        if not asset_name:
            raise ValidationException("Asset name is required.")
        if category_id is not None and not self.category_model.get_by_id(category_id):
            raise ResourceNotFoundException(f"Category with id {category_id} not found.")
        asset_id = self.model.create(
            asset_name, asset_model, serial_number, AssetStatus.AVAILABLE.value,
            manufacturing_date, expiry_date, asset_value, category_id,
        )
        return self.model.get_by_id(asset_id)

    def list_assets(self, token):
        security.require_role(token)
        return self.model.list_all()

    def list_available_assets(self, token):
        security.require_role(token)
        return self.model.list_by_status(AssetStatus.AVAILABLE.value)

    def search_assets(self, token, keyword: str = None, category_name: str = None, sort_by: str = None):
        security.require_role(token)
        return self.model.search(AssetStatus.AVAILABLE.value, keyword, category_name, sort_by)

    def get_asset(self, token, asset_id):
        security.require_role(token)
        asset = self.model.get_by_id(asset_id)
        if not asset:
            raise ResourceNotFoundException(f"Asset with id {asset_id} not found.")
        return asset

    def update_asset(self, token, asset_id, asset_name, asset_model, serial_number,
                      manufacturing_date, expiry_date, asset_value, category_id):
        security.require_role(token, Role.ADMIN)
        if not self.model.get_by_id(asset_id):
            raise ResourceNotFoundException(f"Asset with id {asset_id} not found.")
        if not asset_name:
            raise ValidationException("Asset name is required.")
        self.model.update(asset_id, asset_name, asset_model, serial_number,
                           manufacturing_date, expiry_date, asset_value, category_id)
        return self.model.get_by_id(asset_id)

    def delete_asset(self, token, asset_id: int):
        security.require_role(token, Role.ADMIN)

        asset = self.model.get_by_id(asset_id)
        if not asset:
            raise ResourceNotFoundException(
                f"Asset with id {asset_id} not found."
            )
        try:
            deleted = self.model.delete(asset_id)
        except IntegrityError:
            raise ValidationException(
                "Cannot delete asset because it is associated with existing allocations or service requests."
            )
        if not deleted:
            raise ResourceNotFoundException(
                f"Asset with id {asset_id} not found."
            )
        
    def dashboard_counts(self):
        return {
            "total_assets": self.model.count_all(),
            "available": self.model.count_by_status(AssetStatus.AVAILABLE.value),
            "allocated": self.model.count_by_status(AssetStatus.ALLOCATED.value),
            "under_service": self.model.count_by_status(AssetStatus.UNDER_SERVICE.value),
        }
