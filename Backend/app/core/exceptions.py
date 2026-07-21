class DuplicateReviewError(Exception):
    """Raised when a user tries to review the same game more than once."""


class NotOwnerError(Exception):
    """Raised when a user tries to modify a resource they don't own."""
