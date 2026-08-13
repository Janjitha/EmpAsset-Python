#custom expections
# base one
class AMSException(Exception):
    pass # do nothing

class ResourceNotFoundException(AMSException):
    """Raised when a requested record doesnt exist"""

class DuplicateResourceException(AMSException):
    """Raised when trying to create duplicate record"""

class InvalidTokenException(AMSException):
    """Raised when a JWT is missing or expired or invalid"""

class UnauthorizedException(AMSException):
    """Raised when an user tries to access a feature without req permission"""

class ValidationException(AMSException):
    """user enters invalid input"""

class OperationCancelledException(AMSException):
    """cancels the current operation"""
