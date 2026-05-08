"""Authentication dependencies."""
from typing import Annotated
from uuid import UUID

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer

from src.api.deps.db import DbSession
from src.api.deps.repos import UserRepoDep
from src.core.config import SettingsDep
from src.domain.exceptions import (
    ForbiddenError,
    UnauthorizedError,
    UserInactiveError,
)
from src.domain.models import User
from src.infrastructure.auth.jwt import decode_access_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)


async def get_current_user(
    token: Annotated[str | None, Depends(oauth2_scheme)],
    user_repo: UserRepoDep,
    settings: SettingsDep,
) -> User:
    if not token:
        raise UnauthorizedError("Missing access token")

    payload = decode_access_token(token, settings.jwt_secret)
    user = await user_repo.get(UUID(payload["sub"]))
    if not user:
        raise UnauthorizedError("User not found")
    if not user.is_active:
        raise UserInactiveError("User account is inactive")

    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


async def require_admin(user: CurrentUser) -> User:
    if user.role != "admin":
        raise ForbiddenError("Admin access required")
    return user


AdminUser = Annotated[User, Depends(require_admin)]


async def require_employee(user: CurrentUser) -> User:
    if user.role != "employee":
        raise ForbiddenError("Employee access required")
    return user


EmployeeUser = Annotated[User, Depends(require_employee)]


async def require_kitchen(user: CurrentUser) -> User:
    if user.role != "kitchen":
        raise ForbiddenError("Kitchen access required")
    return user


KitchenUser = Annotated[User, Depends(require_kitchen)]
