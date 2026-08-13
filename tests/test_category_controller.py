import pytest
from common.exceptions import (DuplicateResourceException, UnauthorizedException,)
from controllers.category_controller import CategoryController

controller = CategoryController()

def test_admin_can_create_category(admin_token):
    category = controller.create_category(admin_token, "Laptops", "All laptop assets")
    assert category["category_name"] == "Laptops"

def test_employee_cannot_create_category(employee_token):
    with pytest.raises(UnauthorizedException):
        controller.create_category(employee_token, "Laptops", "All laptop assets")

def test_duplicate_category_name_rejected(admin_token):
    controller.create_category(admin_token, "Monitors", "")
    with pytest.raises(DuplicateResourceException):
        controller.create_category(admin_token, "Monitors", "duplicate")
