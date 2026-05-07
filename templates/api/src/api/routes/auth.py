"""Authentication routes."""
import structlog
from fastapi import APIRouter, status

from src.api.deps.auth import CurrentUser
from src.api.deps.services import AuthSvc
from src.domain.models import (
    AuthResponse,
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    TokenPair,
    UserResponse,
)

router = APIRouter()
logger = structlog.get_logger()


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
async def register(request: RegisterRequest, service: AuthSvc) -> AuthResponse:
    response = await service.register(request)
    logger.info("auth_register_success", user_id=str(response.user.id))
    return response


@router.post("/login", response_model=AuthResponse)
async def login(request: LoginRequest, service: AuthSvc) -> AuthResponse:
    response = await service.login(request)
    logger.info("auth_login_success", user_id=str(response.user.id))
    return response


@router.post("/refresh", response_model=TokenPair)
async def refresh(request: RefreshRequest, service: AuthSvc) -> TokenPair:
    tokens = await service.refresh(request.refresh_token)
    logger.info("auth_token_refreshed")
    return tokens


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(request: RefreshRequest, service: AuthSvc) -> None:
    await service.logout(request.refresh_token)
    logger.info("auth_logout")


@router.get("/me", response_model=UserResponse)
async def me(user: CurrentUser) -> UserResponse:
    return UserResponse(
        id=user.id, email=user.email, role=user.role, created_at=user.created_at
    )
