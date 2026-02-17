"""
Custom exceptions for the application.
"""


class UserNotFoundError(Exception):
    """Raised when a user is not found."""
    pass


class InvalidCredentialsError(Exception):
    """Raised when credentials are invalid."""
    pass


class UserAlreadyExistsError(Exception):
    """Raised when trying to create a user that already exists."""
    pass


class GroupNotFoundError(Exception):
    """Raised when a group is not found."""
    pass


class NotGroupMemberError(Exception):
    """Raised when user is not a member of a group."""
    pass


class NotGroupAdminError(Exception):
    """Raised when user is not an admin of a group."""
    pass

