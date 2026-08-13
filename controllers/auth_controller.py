from common import security
from common.decorators import log_action
from common.exceptions import ResourceNotFoundException, UnauthorizedException, ValidationException
from models.user_model import UserModel

class AuthController:
    def __init__(self):
        self.user_model = UserModel()

    @log_action("LOGIN")
    def login(self, username: str, password: str) -> dict:
        user = self.user_model.get_by_username(username)
        if not user:
            raise UnauthorizedException("Invalid username or password.")
        if not security.verify_password(password, user["password"]):
            raise UnauthorizedException("Invalid username or password.")
        token = security.generate_token(user["username"], user["role"])
        return {"username": user["username"], "role": user["role"], "token": token}

    def forgot_password(self, username: str, new_password: str) -> str:
        user = self.user_model.get_by_username(username)
        if not user:
            raise ResourceNotFoundException(f"No account found for username '{username}'.")
        if not new_password:
            raise ValidationException("New password cannot be empty.")
        self.user_model.update_password(user["id"], security.hash_password(new_password))
        return "Password reset successfully. Please log in with your new password."
