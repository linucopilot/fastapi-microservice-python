class AuthenticationError(Exception):
    """Raised when authentication fails"""
    pass


class AuthorizationError(Exception):
    """Raised when authorization fails"""
    pass


class ValidationError(Exception):
    """Raised when validation fails"""
    pass


class NotFoundError(Exception):
    """Raised when a resource is not found"""
    pass


class DatabaseError(Exception):
    """Raised when database operations fail"""
    pass