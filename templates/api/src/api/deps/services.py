"""Service dependencies."""
from typing import Annotated

from fastapi import Depends

from src.api.deps.repos import RefreshTokenRepoDep, UserRepoDep
from src.core.config import SettingsDep
from src.domain.services.auth_service import AuthService


def get_auth_service(
    user_repo: UserRepoDep,
    token_repo: RefreshTokenRepoDep,
    settings: SettingsDep,
) -> AuthService:
    return AuthService(user_repo, token_repo, settings)


AuthSvc = Annotated[AuthService, Depends(get_auth_service)]
