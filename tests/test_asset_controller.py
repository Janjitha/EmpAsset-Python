import pytest
from common.exceptions import ResourceNotFoundException, UnauthorizedException
from models import AssetStatus
from controllers.asset_controller import AssetController
from controllers.category_controller import CategoryController
asset_controller = AssetController()
category_controller = CategoryController()

def _make_category(admin_token, name="Laptops"):
    return category_controller.create_category(admin_token, name, "")

def test_admin_can_create_asset(admin_token):
    category = _make_category(admin_token)
    asset = asset_controller.create_asset(
        admin_token, "Dell XPS 15", "XPS-15-9530", "SN12345",
        "2024-01-01", "2027-01-01", 1500.0, category["id"],
    )
    assert asset["asset_name"] == "Dell XPS 15"
    assert asset["asset_status"] == AssetStatus.AVAILABLE.value

def test_employee_cannot_create_asset(employee_token):
    with pytest.raises(UnauthorizedException):
        asset_controller.create_asset(
            employee_token, "Dell XPS 15", None, None, None, None, None, None
        )

def test_create_asset_with_unknown_category_raises(admin_token):
    with pytest.raises(ResourceNotFoundException):
        asset_controller.create_asset(
            admin_token, "Dell XPS 15", None, None, None, None, None, 9999
        )
