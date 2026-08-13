from controllers.allocation_controller import AllocationController
from controllers.asset_controller import AssetController
from controllers.asset_request_controller import AssetRequestController
from controllers.dashboard_controller import DashboardController
from controllers.service_request_controller import ServiceRequestController
from controllers.user_controller import UserController
from views.console_view import (
    pause, print_header, print_table, print_table_paginated, prompt, prompt_int, run_safely,
)

asset_controller = AssetController()
allocation_controller = AllocationController()
asset_request_controller = AssetRequestController()
service_request_controller = ServiceRequestController()
user_controller = UserController()
dashboard_controller = DashboardController()

def employee_menu(session: dict) -> None:
    print_header(f"EMPLOYEE DASHBOARD  -  Logged in as {session['username']}")
    print("""
 1. View Asset Catalogue (available assets)
 2. Search / Filter Catalogue
 3. Raise Asset Request
 4. View My Asset Requests
 5. View My Allocations
 6. Return an Allocated Asset
 7. Raise Service Request
 8. View My Service Requests
 9. View Dashboard Summary
10. Change Password
11. Logout
12. Exit Application
""")
    choice = prompt("Select an option")
    actions = {
        "1": view_catalogue, "2": search_catalogue, "3": raise_asset_request,
        "4": view_my_requests, "5": view_my_allocations, "6": return_asset,
        "7": raise_service_request, "8": view_my_service_requests, "9": view_dashboard,
    }
    if choice in actions:
        run_safely(lambda: actions[choice](session))
        pause()
    elif choice == "10":
        run_safely(lambda: change_password(session))
        pause()
    elif choice == "11":
        session["token"], session["role"], session["username"] = None, None, None
        print("\nYou have been logged out.")
    elif choice == "12":
        print("\nGoodbye!")
        raise SystemExit(0)
    else:
        print("Invalid option, please try again.")

def view_catalogue(session):
    print_header("AVAILABLE ASSET CATALOGUE")
    rows = asset_controller.list_available_assets(session["token"])
    print_table_paginated(rows, [
        ("id", "ID"), ("asset_name", "Name"), ("asset_model", "Model"),
        ("category_name", "Category"), ("asset_value", "Value"),
    ])

def search_catalogue(session):
    print_header("SEARCH / FILTER ASSET CATALOGUE")
    print("""
1. Search by keyword (name or model)
2. Filter by category
3. Sort by value (low to high)
4. Sort by value (high to low)
5. Show all available (no filter)
""")
    choice = prompt("Select an option")
    keyword = None
    category_name = None
    sort_by = None

    if choice == "1":
        keyword = prompt("Search keyword")
    elif choice == "2":
        category_name = prompt("Category name (or part of it)")
    elif choice == "3":
        sort_by = "VALUE_LOW"
    elif choice == "4":
        sort_by = "VALUE_HIGH"
    elif choice == "5":
        pass
    else:
        print("Invalid option.")
        return

    rows = asset_controller.search_assets(
        session["token"], keyword=keyword, category_name=category_name, sort_by=sort_by,
    )
    print_table_paginated(rows, [
        ("id", "ID"), ("asset_name", "Name"), ("asset_model", "Model"),
        ("category_name", "Category"), ("asset_value", "Value"),
    ])

def raise_asset_request(session):
    print_header("RAISE ASSET REQUEST")
    view_catalogue(session)
    asset_id = prompt_int("Asset ID to request")
    reason = prompt("Reason for request")
    req = asset_request_controller.raise_request(session["token"], asset_id, reason)
    print(f"Request #{req['id']} submitted with status {req['request_status']}.")

def view_my_requests(session):
    print_header("MY ASSET REQUESTS")
    rows = asset_request_controller.list_my_requests(session["token"])
    print_table(rows, [("id", "ID"), ("asset_name", "Asset"), ("reason", "Reason"), ("request_status", "Status")])

def view_my_allocations(session):
    print_header("MY ALLOCATIONS")
    rows = allocation_controller.list_my_allocations(session["token"])
    print_table(rows, [
        ("id", "ID"), ("asset_name", "Asset"), ("allocated_at", "Allocated At"),
        ("returned", "Returned"), ("returned_at", "Returned At"),
    ])

def return_asset(session):
    print_header("RETURN ALLOCATED ASSET")
    view_my_allocations(session)
    alloc_id = prompt_int("Allocation ID to return")
    allocation_controller.return_asset(session["token"], alloc_id)
    print("Asset returned successfully.")

def raise_service_request(session):
    print_header("RAISE SERVICE REQUEST")
    view_my_allocations(session)
    allocation_id = prompt_int("Allocation ID with the issue (see ID column above)")
    issue_type = prompt("Issue type (e.g. Hardware, Software)")
    description = prompt("Describe the issue")
    req = service_request_controller.raise_request(session["token"], allocation_id, issue_type, description)
    print(f"Service request #{req['id']} submitted with status {req['service_status']}.")

def view_my_service_requests(session):
    print_header("MY SERVICE REQUESTS")
    rows = service_request_controller.list_my_requests(session["token"])
    print_table(rows, [
        ("id", "ID"), ("asset_name", "Asset"), ("issue_type", "Type"), ("service_status", "Status"),
    ])

def view_dashboard(session):
    print_header("MY DASHBOARD SUMMARY")
    data = dashboard_controller.employee_dashboard(session["token"])
    for key, value in data.items():
        print(f"  {key.replace('_', ' ').title():<28}: {value}")

def change_password(session):
    print_header("CHANGE PASSWORD")
    old = prompt("Current password")
    new = prompt("New password")
    user_controller.change_own_password(session["token"], old, new)
    print("Password changed successfully.")
