from models import ServiceStatus
from controllers.allocation_controller import AllocationController
from controllers.asset_controller import AssetController
from controllers.asset_request_controller import AssetRequestController
from controllers.category_controller import CategoryController
from controllers.dashboard_controller import DashboardController
from controllers.service_request_controller import ServiceRequestController
from controllers.user_controller import UserController
from views.console_view import (
    pause, print_header, print_table, print_table_paginated, prompt,
    prompt_choice, prompt_float, prompt_int, run_safely,
)
category_controller = CategoryController()
asset_controller = AssetController()
allocation_controller = AllocationController()
asset_request_controller = AssetRequestController()
service_request_controller = ServiceRequestController()
user_controller = UserController()
dashboard_controller = DashboardController()

def admin_menu(session: dict) -> None:
    print_header(f"ADMIN DASHBOARD  -  Logged in as {session['username']}")
    print("""
 1. Manage Categories
 2. Manage Assets
 3. Manage Users
 4. Manage Allocations
 5. Manage Asset Requests
 6. Manage Service Requests
 7. View Dashboard Summary
 8. Change Password
 9. Logout
10. Exit Application
""")
    choice = prompt("Select an option")
    actions = {
        "1": manage_categories, "2": manage_assets, "3": manage_users,
        "4": manage_allocations, "5": manage_asset_requests,
        "6": manage_service_requests, "7": view_dashboard,
    }
    if choice in actions:
        run_safely(lambda: actions[choice](session))
        pause()
    elif choice == "8":
        run_safely(lambda: change_password(session))
        pause()
    elif choice == "9":
        session["token"], session["role"], session["username"] = None, None, None
        print("\nYou have been logged out.")
    elif choice == "10":
        print("\nGoodbye!")
        raise SystemExit(0)
    else:
        print("Invalid option, please try again.")

# categories
def manage_categories(session):
    print_header("MANAGE CATEGORIES")
    print("1. List  2. Add  3. Update  4. Delete")
    choice = prompt("Select an option")
    token = session["token"]
    if choice == "1":
        rows = category_controller.list_categories(token)
        print_table(rows, [("id", "ID"), ("category_name", "Category"), ("description", "Description")])
    elif choice == "2":
        name = prompt("Category name")
        desc = prompt("Description", required=False)
        cat = category_controller.create_category(token, name, desc)
        print(f"Created category #{cat['id']}: {cat['category_name']}")
    elif choice == "3":
        rows = category_controller.list_categories(token)
        print_table(rows, [("id", "ID"), ("category_name", "Category"), ("description", "Description")])
        cid = prompt_int("Category ID to update")
        existing = category_controller.get_category(token, cid)
        print(f"Current Name        : {existing['category_name']}")
        print(f"Current Description : {existing['description']}")
        name = prompt("New category name (Press Enter to keep current)", required=False)
        desc = prompt("New description (Press Enter to keep current)", required=False)
        if not name.strip() and not desc.strip():
            print("No changes made.")
        else:
            cat = category_controller.update_category(token, cid, name, desc)
            print(f"Updated category #{cat['id']}: {cat['category_name']}")
    elif choice == "4":
        rows = category_controller.list_categories(token)
        print_table(rows, [("id", "ID"), ("category_name", "Category"), ("description", "Description")])
        cid = prompt_int("Category ID to delete")
        category_controller.delete_category(token, cid)
        print("Category deleted.")
    else:
        print("Invalid option.")


# assets
def manage_assets(session):
    print_header("MANAGE ASSETS")
    print("1. List  2. Add  3. Update  4. Delete")
    choice = prompt("Select an option")
    token = session["token"]
    if choice == "1":
        rows = asset_controller.list_assets(token)
        print_table_paginated(rows, [
            ("id", "ID"), ("asset_name", "Name"), ("asset_model", "Model"),
            ("asset_status", "Status"), ("category_name", "Category"), ("asset_value", "Value"),
        ])
    elif choice == "2":
        name = prompt("Asset name")
        model = prompt("Model", required=False)
        serial = prompt("Serial number", required=False)
        mfg = prompt("Manufacturing date (YYYY-MM-DD)", required=False)
        exp = prompt("Expiry date (YYYY-MM-DD)", required=False)
        value = prompt_float("Asset value", required=False)
        cats = category_controller.list_categories(token)
        print_table(cats, [("id", "ID"), ("category_name", "Category")])
        cid = prompt_int("Category ID", required=False)
        asset = asset_controller.create_asset(token, name, model, serial, mfg, exp, value, cid)
        print(f"Created asset #{asset['id']}: {asset['asset_name']}")
    elif choice == "3":
        aid = prompt_int("Asset ID")
        name = prompt("New asset name")
        model = prompt("New model", required=False)
        serial = prompt("New serial number", required=False)
        mfg = prompt("New manufacturing date (YYYY-MM-DD)", required=False)
        exp = prompt("New expiry date (YYYY-MM-DD)", required=False)
        value = prompt_float("New asset value", required=False)
        cid = prompt_int("New category ID", required=False)
        asset = asset_controller.update_asset(token, aid, name, model, serial, mfg, exp, value, cid)
        print(f"Updated asset #{asset['id']}: {asset['asset_name']}")
    elif choice == "4":
        rows = asset_controller.list_assets(token)
        print_table_paginated(rows, [
            ("id", "ID"), ("asset_name", "Name"), ("asset_model", "Model"),
            ("asset_status", "Status"), ("category_name", "Category"), ("asset_value", "Value"),
        ])
        aid = prompt_int("Asset ID to delete")
        asset_controller.delete_asset(token, aid)
        print("Asset deleted.")
    else:
        print("Invalid option.")


# users
def manage_users(session):
    print_header("MANAGE USERS")
    print("1. List  2. Add  3. Delete")
    choice = prompt("Select an option")
    token = session["token"]
    if choice == "1":
        rows = user_controller.list_users(token)
        print_table(rows, [("id", "ID"), ("username", "Username"), ("role", "Role"), ("created_at", "Created At")])
    elif choice == "2":
        username = prompt("Username")
        password = prompt("Password")
        role = prompt_choice("Role", ["ADMIN", "EMPLOYEE"])
        user = user_controller.create_user(token, username, password, role)
        print(f"Created user #{user['id']}: {user['username']} ({user['role']})")
    elif choice == "3":
        rows = user_controller.list_users(token)
        print_table(rows, [("id", "ID"), ("username", "Username"), ("role", "Role"), ("created_at", "Created At")])
        uid = prompt_int("User ID to delete")
        user_controller.delete_user(token, uid)
        print("User deleted.")
    else:
        print("Invalid option.")


# allocations
def manage_allocations(session):
    print_header("MANAGE ALLOCATIONS")
    print("1. List all  2. Allocate asset to employee  3. Mark allocation returned")
    choice = prompt("Select an option")
    token = session["token"]
    if choice == "1":
        rows = allocation_controller.list_allocations(token)
        print_table(rows, [
            ("id", "ID"), ("employee_username", "Employee"), ("asset_name", "Asset"),
            ("allocated_at", "Allocated At"), ("returned", "Returned"),
        ])
    elif choice == "2":
        rows = asset_controller.list_available_assets(token)
        print_table(rows, [("id", "ID"), ("asset_name", "Name"), ("asset_status", "Status")])
        aid = prompt_int("Asset ID to allocate")
        users = user_controller.list_users(token, role="EMPLOYEE")
        print_table(users, [("id", "ID"), ("username", "Username")])
        uid = prompt_int("Employee ID")
        alloc = allocation_controller.allocate_asset(token, uid, aid)
        print(f"Allocated asset #{alloc['asset_id']} to employee #{alloc['employee_id']}.")
    elif choice == "3":
        alloc_id = prompt_int("Allocation ID")
        allocation_controller.return_asset(token, alloc_id)
        print("Allocation marked as returned; asset is available again.")
    else:
        print("Invalid option.")


# asset requests
def manage_asset_requests(session):
    print_header("MANAGE ASSET REQUESTS")
    print("1. List all  2. Approve  3. Reject")
    choice = prompt("Select an option")
    token = session["token"]
    if choice == "1":
        rows = asset_request_controller.list_all_requests(token)
        print_table(rows, [
            ("id", "ID"), ("employee_username", "Employee"), ("asset_name", "Asset"),
            ("reason", "Reason"), ("request_status", "Status"),
        ])
    elif choice == "2":
        rid = prompt_int("Request ID to approve")
        asset_request_controller.approve_request(token, rid)
        print("Request approved and asset allocated.")
    elif choice == "3":
        rid = prompt_int("Request ID to reject")
        asset_request_controller.reject_request(token, rid)
        print("Request rejected.")
    else:
        print("Invalid option.")


# service requests
def manage_service_requests(session):
    print_header("MANAGE SERVICE REQUESTS")
    print("1. List all  2. Update status")
    choice = prompt("Select an option")
    token = session["token"]
    if choice == "1":
        rows = service_request_controller.list_all_requests(token)
        print_table(rows, [
            ("id", "ID"), ("employee_username", "Employee"), ("asset_name", "Asset"),
            ("issue_type", "Issue Type"), ("service_status", "Status"),
        ])
    elif choice == "2":
        rid = prompt_int("Service request ID")
        status = prompt_choice("New status", ["OPEN", "IN_PROGRESS", "RESOLVED"])
        service_request_controller.update_status(token, rid, ServiceStatus(status))
        print("Service request status updated.")
    else:
        print("Invalid option.")


# dashboard
def view_dashboard(session):
    print_header("ADMIN DASHBOARD SUMMARY")
    data = dashboard_controller.admin_dashboard(session["token"])
    for key, value in data.items():
        print(f"  {key.replace('_', ' ').title():<28}: {value}")


def change_password(session):
    print_header("CHANGE PASSWORD")
    old = prompt("Current password")
    new = prompt("New password")
    user_controller.change_own_password(session["token"], old, new)
    print("Password changed successfully.")
