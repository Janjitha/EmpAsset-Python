import pytest

from config import db_config
from common.security import hash_password
from models import Role
from models.user_model import UserModel
from controllers.auth_controller import AuthController

#fixture - reusable setup method
@pytest.fixture(autouse=True)
def temp_database(monkeypatch):
    monkeypatch.setattr(db_config, "DB_NAME", db_config.TEST_DB_NAME)
    db_config.reset_db()
    yield

@pytest.fixture
def admin_user():
    model = UserModel()
    model.create("admin", hash_password("Admin@123"), Role.ADMIN.value)
    return {"username": "admin", "password": "Admin@123"}

@pytest.fixture
def employee_user():
    model = UserModel()
    model.create("jdoe", hash_password("Employee@123"), Role.EMPLOYEE.value)
    return {"username": "jdoe", "password": "Employee@123"}

@pytest.fixture
def admin_token(admin_user):
    result = AuthController().login(admin_user["username"], admin_user["password"])
    return result["token"]

@pytest.fixture
def employee_token(employee_user):
    result = AuthController().login(employee_user["username"], employee_user["password"])
    return result["token"]

@pytest.fixture
def other_employee_user():
    model = UserModel()
    model.create("asmith", hash_password("Employee@123"), Role.EMPLOYEE.value)
    return {"username": "asmith", "password": "Employee@123"}

@pytest.fixture
def other_employee_token(other_employee_user):
    result = AuthController().login(other_employee_user["username"], other_employee_user["password"])
    return result["token"]