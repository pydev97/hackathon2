"""Repository dependencies."""
from typing import Annotated

from fastapi import Depends

from src.api.deps.db import DbSession
from src.infrastructure.repositories.refresh_token_repository import (
    RefreshTokenRepository,
)
from src.infrastructure.repositories.user_repository import UserRepository


def get_user_repo(db: DbSession) -> UserRepository:
    return UserRepository(db)


def get_refresh_token_repo(db: DbSession) -> RefreshTokenRepository:
    return RefreshTokenRepository(db)


UserRepoDep = Annotated[UserRepository, Depends(get_user_repo)]
RefreshTokenRepoDep = Annotated[RefreshTokenRepository, Depends(get_refresh_token_repo)]
