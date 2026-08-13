from common import security
from common.exceptions import DuplicateResourceException, ResourceNotFoundException, ValidationException
from models import Role
from models.category_model import CategoryModel

class CategoryController:
    def __init__(self):
        self.model = CategoryModel()

    def create_category(self, token: str, category_name: str, description: str = ""):
        security.require_role(token, Role.ADMIN)
        if not category_name:
            raise ValidationException("Category name is required.")
        if self.model.get_by_name(category_name):
            raise DuplicateResourceException(f"Category '{category_name}' already exists.")
        category_id = self.model.create(category_name, description)
        return self.model.get_by_id(category_id)

    def list_categories(self, token: str):
        security.require_role(token)  # any authenticated user
        return self.model.list_all()

    def get_category(self, token: str, category_id: int):
        security.require_role(token)
        category = self.model.get_by_id(category_id)
        if not category:
            raise ResourceNotFoundException(f"Category with id {category_id} not found.")
        return category

    def update_category(self, token: str, category_id: int, category_name: str, description: str):
        security.require_role(token, Role.ADMIN)
        existing = self.model.get_by_id(category_id)
        if not existing:
            raise ResourceNotFoundException(f"Category with id {category_id} not found.")
        if not category_name:
            raise ValidationException("Category name is required.")
        self.model.update(category_id, category_name, description)
        return self.model.get_by_id(category_id)

    def delete_category(self, token: str, category_id: int):
        security.require_role(token, Role.ADMIN)
        if not self.model.get_by_id(category_id):
            raise ResourceNotFoundException(f"Category with id {category_id} not found.")
        if self.model.count_assets_in_category(category_id) > 0:
            raise ValidationException(
                "Cannot delete a category that still has assets assigned to it."
            )
        self.model.delete(category_id)
        return True
