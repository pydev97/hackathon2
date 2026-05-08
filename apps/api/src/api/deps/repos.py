"""Repository dependencies."""
from typing import Annotated

from fastapi import Depends

from src.api.deps.db import DbSession
from src.infrastructure.repositories.audit_log_repository import AuditLogRepository
from src.infrastructure.repositories.menu_repository import (
    MenuItemRepository,
    MenuRepository,
)
from src.infrastructure.repositories.order_repository import OrderRepository
from src.infrastructure.repositories.refresh_token_repository import (
    RefreshTokenRepository,
)
from src.infrastructure.repositories.user_repository import UserRepository


def get_user_repo(db: DbSession) -> UserRepository:
    return UserRepository(db)


def get_refresh_token_repo(db: DbSession) -> RefreshTokenRepository:
    return RefreshTokenRepository(db)


def get_menu_repo(db: DbSession) -> MenuRepository:
    return MenuRepository(db)


def get_menu_item_repo(db: DbSession) -> MenuItemRepository:
    return MenuItemRepository(db)


def get_order_repo(db: DbSession) -> OrderRepository:
    return OrderRepository(db)


def get_audit_log_repo(db: DbSession) -> AuditLogRepository:
    return AuditLogRepository(db)


UserRepoDep = Annotated[UserRepository, Depends(get_user_repo)]
RefreshTokenRepoDep = Annotated[RefreshTokenRepository, Depends(get_refresh_token_repo)]
MenuRepoDep = Annotated[MenuRepository, Depends(get_menu_repo)]
MenuItemRepoDep = Annotated[MenuItemRepository, Depends(get_menu_item_repo)]
OrderRepoDep = Annotated[OrderRepository, Depends(get_order_repo)]
AuditLogRepoDep = Annotated[AuditLogRepository, Depends(get_audit_log_repo)]
