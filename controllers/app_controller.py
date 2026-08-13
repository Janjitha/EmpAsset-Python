import config
from common import security
from config.db_config import init_db
from models import Role
from models.user_model import UserModel
from common.exceptions import OperationCancelledException
from views.admin_view import admin_menu
from views.console_view import print_header
from views.employee_view import employee_menu
from views.login_view import login_menu

# bootstrap - initial setup of appl
def bootstrap() -> None:
    #create tables if needed, ensure a default admin account exists
    init_db()
    user_model = UserModel()
    if not user_model.get_by_username(config.DEFAULT_ADMIN_USERNAME):
        user_model.create(
            config.DEFAULT_ADMIN_USERNAME,
            security.hash_password(config.DEFAULT_ADMIN_PASSWORD),
            Role.ADMIN.value,
        )

# main func
def run() -> None:
    bootstrap()
    print_header("WELCOME TO THE ASSET MANAGEMENT SYSTEM")
    # session dict to store logged in users info
    session = {"token": None, "role": None, "username": None}
    while True:
        try:
            if not session["token"]:
                login_menu(session)
            elif session["role"] == Role.ADMIN.value:
                admin_menu(session)
            else:
                employee_menu(session)
        except SystemExit:
            break
        except (KeyboardInterrupt, OperationCancelledException):
            # Ctrl+C or Ctrl+Z also handled
            print("\n\nInterrupted. Goodbye!")
            break
