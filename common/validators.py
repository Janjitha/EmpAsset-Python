import re
from common.exceptions import ValidationException
# Password strength check using regex
# regex is just a pattern used to match text
# The (?=..)-lookaheads-atleast one need to have 
PASSWORD_PATTERN = re.compile(
    r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[!@#$%^&*()_+\-=]).{8,}$"
)
def validate_password_strength(password: str) -> None:
    if not password or not PASSWORD_PATTERN.match(password):
        raise ValidationException(
            "Password must be at least 8 characters long and include an "
            "uppercase letter, a lowercase letter, a digit, and a special "
            "character (e.g. Admin@123)."
        )
