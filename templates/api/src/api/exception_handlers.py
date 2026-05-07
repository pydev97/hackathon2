"""Map domain exceptions to HTTP responses."""
import structlog
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from src.domain.exceptions import (
    BusinessRuleError,
    ConflictError,
    DomainError,
    ForbiddenError,
    NotFoundError,
    UnauthorizedError,
    ValidationError,
)

logger = structlog.get_logger()


def _make_response(status_code: int, code: str, message: str, details: dict, request_id: str) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "code": code,
                "message": message,
                "details": details,
                "requestId": request_id,
            }
        },
    )


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(NotFoundError)
    async def not_found_handler(request: Request, exc: NotFoundError) -> JSONResponse:
        request_id = getattr(request.state, "request_id", "")
        logger.warning("domain_error", code=exc.code, message=exc.message)
        return _make_response(404, exc.code, exc.message, exc.details, request_id)

    @app.exception_handler(ValidationError)
    async def validation_handler(request: Request, exc: ValidationError) -> JSONResponse:
        request_id = getattr(request.state, "request_id", "")
        return _make_response(422, exc.code, exc.message, exc.details, request_id)

    @app.exception_handler(ConflictError)
    async def conflict_handler(request: Request, exc: ConflictError) -> JSONResponse:
        request_id = getattr(request.state, "request_id", "")
        return _make_response(409, exc.code, exc.message, exc.details, request_id)

    @app.exception_handler(UnauthorizedError)
    async def unauthorized_handler(request: Request, exc: UnauthorizedError) -> JSONResponse:
        request_id = getattr(request.state, "request_id", "")
        return _make_response(401, exc.code, exc.message, exc.details, request_id)

    @app.exception_handler(ForbiddenError)
    async def forbidden_handler(request: Request, exc: ForbiddenError) -> JSONResponse:
        request_id = getattr(request.state, "request_id", "")
        return _make_response(403, exc.code, exc.message, exc.details, request_id)

    @app.exception_handler(BusinessRuleError)
    async def business_handler(request: Request, exc: BusinessRuleError) -> JSONResponse:
        request_id = getattr(request.state, "request_id", "")
        return _make_response(400, exc.code, exc.message, exc.details, request_id)

    @app.exception_handler(DomainError)
    async def domain_handler(request: Request, exc: DomainError) -> JSONResponse:
        request_id = getattr(request.state, "request_id", "")
        logger.error("unhandled_domain_error", code=exc.code, message=exc.message)
        return _make_response(500, exc.code, exc.message, exc.details, request_id)
