"""Service dependencies."""
from typing import Annotated

from fastapi import Depends

from src.api.deps.repos import (
    AuditLogRepoDep,
    MenuItemRepoDep,
    MenuRepoDep,
    OrderRepoDep,
    RefreshTokenRepoDep,
    UserRepoDep,
)
from src.core.config import SettingsDep
from src.domain.services.auth_service import AuthService
from src.domain.services.menu_service import MenuService
from src.domain.services.order_service import OrderService
from src.domain.services.report_service import ReportService


def get_auth_service(
    user_repo: UserRepoDep,
    token_repo: RefreshTokenRepoDep,
    settings: SettingsDep,
) -> AuthService:
    return AuthService(user_repo, token_repo, settings)


def get_menu_service(
    menu_repo: MenuRepoDep,
    item_repo: MenuItemRepoDep,
) -> MenuService:
    return MenuService(menu_repo, item_repo)


def get_order_service(
    menu_repo: MenuRepoDep,
    item_repo: MenuItemRepoDep,
    order_repo: OrderRepoDep,
    audit_repo: AuditLogRepoDep,
) -> OrderService:
    return OrderService(menu_repo, item_repo, order_repo, audit_repo)


def get_report_service(
    order_repo: OrderRepoDep,
) -> ReportService:
    return ReportService(order_repo)


AuthSvc = Annotated[AuthService, Depends(get_auth_service)]
MenuSvc = Annotated[MenuService, Depends(get_menu_service)]
OrderSvc = Annotated[OrderService, Depends(get_order_service)]
ReportSvc = Annotated[ReportService, Depends(get_report_service)]
