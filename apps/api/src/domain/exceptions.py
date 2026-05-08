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


# Menu-specific
class MenuNotFoundError(NotFoundError):
    code = "MENU_NOT_FOUND"


class NoMenuTodayError(NotFoundError):
    code = "NO_MENU_TODAY"


class MenuDateExistsError(ConflictError):
    code = "MENU_DATE_EXISTS"


class MenuLockedError(BusinessRuleError):
    code = "MENU_LOCKED"


class MenuItemNotFoundError(NotFoundError):
    code = "MENU_ITEM_NOT_FOUND"


class AvailableCountBelowOrdersError(BusinessRuleError):
    code = "AVAILABLE_COUNT_BELOW_ORDERS"


# Order-specific
class OrderNotFoundError(NotFoundError):
    code = "ORDER_NOT_FOUND"


class AlreadyOrderedError(ConflictError):
    code = "ALREADY_ORDERED"


class ItemSoldOutError(ConflictError):
    code = "ITEM_SOLD_OUT"


class ItemNotInMenuError(BusinessRuleError):
    code = "ITEM_NOT_IN_MENU"


class DuplicateItemsError(ValidationError):
    code = "DUPLICATE_ITEMS"


class OrderAlreadyCancelledError(BusinessRuleError):
    code = "ORDER_ALREADY_CANCELLED"


class MenuLockedCannotCancelError(BusinessRuleError):
    code = "MENU_LOCKED_CANNOT_CANCEL"
