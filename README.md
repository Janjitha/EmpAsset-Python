# EmpAsset — Asset Management System (Python Version)

A console-based **Asset Management System (AMS)** that lets an organization track IT/office assets, allocate them to employees, and manage service requests — built with **Python**, **MySQL**, and a clean **MVC (Model-View-Controller)** architecture.

> This is the **Python rewrite** of my original [EmpAsset Java project](#-related-project). Same core idea, re-built from scratch in Python to practice the language and OOP design outside of Java.

---

## What This Project Does

EmpAsset simulates a real company's asset workflow, with two types of users:

- **Admin** — manages categories, assets, users, approves/rejects asset requests and service requests, allocates/returns assets, views dashboard statistics.
- **Employee** — logs in, browses available assets, raises asset requests, raises service requests for assets allocated to them, views their own allocations.

It runs entirely in the terminal (console UI) and talks to a MySQL database for persistence.

---

## Tech Stack

| Layer          | Technology                                  |
|----------------|----------------------------------------------|
| Language       | Python 3                                     |
| Database       | MySQL (via `mysql-connector-python`)         |
| Auth           | JWT (`PyJWT`) + password hashing (`bcrypt`)  |
| Testing        | `pytest`                                     |
| Architecture   | MVC (Models / Views / Controllers)           |

---

## Project Structure

```
EmpAsset-Python/
│
├── main.py                    # Entry point — run this to start the app
├── requirements.txt           # Python dependencies
├── schema.sql                 # MySQL table definitions (auto-run on startup)
├── pytest.ini                 # Pytest configuration
├── .gitignore
│
├── config/
│   ├── __init__.py            # App-wide constants (JWT secret, default admin, log path, page size)
│   └── db_config.py           # DB connection, schema loading, migrations, query helpers
│
├── models/                    # Data layer — one model per DB table
│   ├── __init__.py            # Shared enums: Role, AssetStatus, RequestStatus, ServiceStatus
│   ├── user_model.py
│   ├── category_model.py
│   ├── asset_model.py
│   ├── allocation_model.py
│   ├── asset_request_model.py
│   └── service_request_model.py
│
├── controllers/                # Business logic layer
│   ├── app_controller.py       # Bootstraps the app, creates default admin, main session loop
│   ├── auth_controller.py      # Login / password logic
│   ├── user_controller.py      # User CRUD (admin)
│   ├── category_controller.py  # Asset category CRUD
│   ├── asset_controller.py     # Asset CRUD, status transitions
│   ├── allocation_controller.py    # Allocate / return assets to employees
│   ├── asset_request_controller.py # Employee asset requests, admin approve/reject
│   ├── service_request_controller.py # Employee service/repair requests
│   └── dashboard_controller.py # Aggregated stats for the admin dashboard
│
├── views/                      # Console UI layer (menus, prompts, output formatting)
│   ├── console_view.py         # Shared helpers: print_header, prompt, pause, run_safely
│   ├── login_view.py           # Login / forgot-password menu
│   ├── admin_view.py           # Admin menu tree
│   └── employee_view.py        # Employee menu tree
│
├── common/                     # Cross-cutting utilities
│   ├── security.py             # Password hashing (bcrypt) + JWT generation/verification
│   ├── validators.py           # Input validation helpers (e.g. password strength)
│   ├── decorators.py           # e.g. @log_action — logs every controller action
│   ├── exceptions.py           # Custom exception hierarchy (AMSException and subclasses)
│   └── logger.py               # Writes app activity to ams_app.log
│
└── tests/                      # Pytest test suite (one file per controller, plus security)
    ├── conftest.py
    ├── test_auth_controller.py
    ├── test_user_controller.py
    ├── test_category_controller.py
    ├── test_asset_controller.py
    ├── test_allocation_controller.py
    ├── test_asset_request_controller.py
    ├── test_service_request_controller.py
    ├── test_dashboard_controller.py
    └── test_security.py
```

---

## Architecture — How It Fits Together

```
views/  -- calls -->  controllers/  -- calls -->  models/  -- queries -->  MySQL (config/db_config.py)
   ^                       |
   |                       v
console_view.py      common/ (security, validators, decorators, logger, exceptions)
```

- **Views** only handle console input/output (menus, prompts) — no business logic.
- **Controllers** contain the actual business rules (e.g., "can't allocate an asset that's already ALLOCATED") and call models to read/write data.
- **Models** are the only layer that talks to the database, one model per table.
- **`common/`** holds logic shared across every layer: hashing passwords, validating input, custom exceptions, and the `@log_action` decorator that automatically logs what each controller method does.

---

## Database Schema

Defined in `schema.sql` and auto-applied on first run by `config/db_config.py` (`init_db()` — safe to re-run, uses `IF NOT EXISTS`).

| Table               | Purpose                                                      |
|---------------------|---------------------------------------------------------------|
| `users`             | Admins and employees. `role` restricted to `ADMIN` / `EMPLOYEE`. |
| `categories`        | Asset categories (e.g., Laptop, Monitor).                    |
| `assets`            | Physical assets. `asset_status`: `AVAILABLE`, `ALLOCATED`, `UNDER_SERVICE`. Linked to a category. |
| `asset_allocations` | Records which employee currently/previously holds which asset. |
| `asset_requests`    | Employee requests to be given an asset. `request_status`: `PENDING`, `APPROVED`, `REJECTED`. |
| `service_requests`  | Employee-raised repair/service issues for an allocated asset. `service_status`: `OPEN`, `IN_PROGRESS`, `RESOLVED`. |

`db_config.py` also includes a small **migration system** (`_COLUMN_MIGRATIONS`) — it checks if a column already exists before adding it, so re-running the app on an older database won't error out or duplicate columns.

---

## Authentication & Security

- Passwords are **never stored in plain text** — hashed with **bcrypt** (`common/security.py`).
- On successful login, the server issues a **JWT** (signed with `PyJWT`, `HS256`, configurable expiry) containing the username and role as claims — this mimics stateless, token-based authentication even though it's a console app.
- A **default admin account** (`admin` / `Admin@123`) is auto-created the first time the app runs, so there's always a way to log in — this should be changed immediately in any real deployment.

---

## Getting Started

### 1. Prerequisites
- Python 3.9+
- A running MySQL server

### 2. Clone and install dependencies
```bash
git clone https://github.com/Janjitha/EmpAsset-Python.git
cd EmpAsset-Python
pip install -r requirements.txt
```

### 3. Configure the database (environment variables)
The app reads DB credentials from environment variables, with sensible local defaults if you skip this step:

| Variable             | Default             |
|-----------------------|---------------------|
| `AMS_DB_HOST`          | `localhost`         |
| `AMS_DB_PORT`          | `3306`               |
| `AMS_DB_USER`          | `ams_user`           |
| `AMS_DB_PASSWORD`      | `ams_pass123`        |
| `AMS_DB_NAME`          | `ams_asset_db`       |
| `AMS_JWT_SECRET`       | `ams-capstone-super-secret-signing-key-2026` (change for real use) |
| `AMS_JWT_EXPIRY_MINUTES` | `60`               |
| `AMS_LOG_FILE`         | `ams_app.log`        |
| `AMS_PAGE_SIZE`        | `5`                   |

You don't need to create the database manually — `init_db()` creates it (and all tables) automatically on first run.

### 4. Run the app
```bash
python main.py
```

### 5. Log in
Use the auto-created default admin account on first run:
```
Username: admin
Password: Admin@123
```

---

## Running Tests

```bash
pytest
```

Test configuration lives in `pytest.ini`. Each controller has its own dedicated test file under `tests/`, plus a separate suite for the security/auth utilities (`test_security.py`).

---

## Logging

Every significant controller action is logged (via the `@log_action` decorator in `common/decorators.py`) to `ams_app.log` at the project root — useful for tracing what happened during a session without cluttering the console UI. This file is intentionally **git-ignored** since it's a local runtime artifact, not source code.

---

## Related Project

This is the Python counterpart to my original Java implementation of the same system.
**Java version:** https://github.com/Janjitha/EmpAsset

Both projects solve the same problem (asset tracking, allocation, service requests) — this repo exists to show the same design implemented idiomatically in Python (MVC, JWT auth, bcrypt hashing, pytest suite) rather than Java.

---

## Author

**Janjitha**
Capstone project — GitHub: [@Janjitha](https://github.com/Janjitha)
