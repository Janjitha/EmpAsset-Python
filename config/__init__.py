import os # to read env variables
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# jwt settings
JWT_SECRET = os.environ.get("AMS_JWT_SECRET", "ams-capstone-super-secret-signing-key-2026")
JWT_ALGORITHM = "HS256"
JWT_EXPIRY_MINUTES = int(os.environ.get("AMS_JWT_EXPIRY_MINUTES", "60"))

# default admin account created automatically on first run
DEFAULT_ADMIN_USERNAME = "admin"
DEFAULT_ADMIN_PASSWORD = "Admin@123"

# where the app writes its log file (see common/logger.py).
LOG_FILE = os.environ.get("AMS_LOG_FILE", str(BASE_DIR / "ams_app.log"))

# pagination - how many rows to show per page 
PAGE_SIZE = int(os.environ.get("AMS_PAGE_SIZE", "5"))
