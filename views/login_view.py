from common.exceptions import AMSException
from controllers.auth_controller import AuthController
from views.console_view import pause, print_header, prompt, run_safely

auth_controller = AuthController()

def login_menu(session: dict) -> None:
    print_header("ASSET MANAGEMENT SYSTEM - LOGIN")
    print("1. Login\n2. Forgot Password\n3. Exit")
    choice = prompt("Select an option")
    if choice == "1":
        username = prompt("Username")
        password = prompt("Password")
        try:
            result = auth_controller.login(username, password)
            session["token"] = result["token"]
            session["role"] = result["role"]
            session["username"] = result["username"]
            print(f"\nWelcome, {session['username']}! Logged in as {session['role']}.")
        except AMSException as exc:
            print(f"\n[ERROR] {exc}")
            pause()
    elif choice == "2":
        username = prompt("Username")
        new_password = prompt("New password")
        run_safely(lambda: print(auth_controller.forgot_password(username, new_password)))
        pause()
    elif choice == "3":
        print("\nGoodbye!")
        raise SystemExit(0)
    else:
        print("Invalid option, please try again.")
