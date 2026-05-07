"""Domain exception hierarchy."""


class DomainError(Exception):
    """Base exception for domain errors."""

    code: str = "DOMAIN_ERROR"

    def __init__(self, message: str = "", details: dict | None = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}


class NotFoundError(DomainError):
    code = "NOT_FOUND"


class ValidationError(DomainError):
    code = "VALIDATION_ERROR"


class ConflictError(DomainError):
    code = "CONFLICT"


class UnauthorizedError(DomainError):
    code = "UNAUTHORIZED"


class ForbiddenError(DomainError):
    code = "FORBIDDEN"


class BusinessRuleError(DomainError):
    code = "BUSINESS_RULE_VIOLATION"


# Auth-specific
class InvalidCredentialsError(UnauthorizedError):
    code = "INVALID_CREDENTIALS"


class TokenExpiredError(UnauthorizedError):
    code = "TOKEN_EXPIRED"


class InvalidTokenError(UnauthorizedError):
    code = "INVALID_TOKEN"


class UserAlreadyExistsError(ConflictError):
    code = "USER_ALREADY_EXISTS"


class UserNotFoundError(NotFoundError):
    code = "USER_NOT_FOUND"


class UserInactiveError(ForbiddenError):
    code = "USER_INACTIVE"
