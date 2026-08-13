#Password hashing and JWT authentication
import datetime
import bcrypt # hashes pass using random salt(value)
# stateless authentication-server dont store user session data,client sends jwt token for every request and server verifies it
import jwt
import config
from common.exceptions import InvalidTokenException, UnauthorizedException
# encrypts plain text using bcrypt algo
def hash_password(plain_password: str) -> str:
    """Hash a plain-text password using bcrypt."""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(plain_password.encode("utf-8"), salt).decode("utf-8")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Check a plain-text password against a stored bcrypt hash."""
    return bcrypt.checkpw(
        plain_password.encode("utf-8"), hashed_password.encode("utf-8")
    )
#jwt token
def generate_token(username: str, role: str) -> str:
    """Create a signed JWT containing the username and role as claims."""
    now = datetime.datetime.now(datetime.timezone.utc)
    payload = {
        "sub": username,
        "role": role,
        "iat": now,
        "exp": now + datetime.timedelta(minutes=config.JWT_EXPIRY_MINUTES),
    }
    return jwt.encode(payload, config.JWT_SECRET, algorithm=config.JWT_ALGORITHM)


def decode_token(token: str) -> dict:
    #Decode and verify JWT if failed show InvalidTokenException
    if not token:
        raise InvalidTokenException("You are not logged in.")
    try:
        return jwt.decode(token, config.JWT_SECRET, algorithms=[config.JWT_ALGORITHM])
    except jwt.ExpiredSignatureError as exc:
        raise InvalidTokenException("Your session has expired. Please log in again.") from exc
    except jwt.InvalidTokenError as exc:
        raise InvalidTokenException("Invalid authentication token.") from exc
# role based authentication
def require_role(token: str, *allowed_roles: str) -> dict:
    payload = decode_token(token)
    if allowed_roles:
        allowed_values = [r.value if hasattr(r, "value") else r for r in allowed_roles]
        if payload.get("role") not in allowed_values:
            raise UnauthorizedException(
                f"Access denied. This action requires role: {', '.join(allowed_values)}"
            )
    return payload
