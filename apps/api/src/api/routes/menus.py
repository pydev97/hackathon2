"""Menu management routes (Admin)."""
from uuid import UUID

from fastapi import APIRouter, Query, status

from src.api.deps.auth import AdminUser
from src.api.deps.services import MenuSvc
from src.domain.models import (
    CreateMenuItemRequest,
    CreateMenuRequest,
    MenuDetailResponse,
    MenuItemResponse,
    MenuResponse,
    UpdateMenuItemRequest,
)

router = APIRouter()


@router.post("", response_model=MenuResponse, status_code=status.HTTP_201_CREATED)
async def create_menu(
    request: CreateMenuRequest, service: MenuSvc, user: AdminUser
) -> MenuResponse:
    menu = await service.create_menu(request.date, request.cutoff_time, user.id)
    return MenuResponse(
        id=menu.id,
        date=menu.date,
        cutoff_time=menu.cutoff_time,
        status=menu.status,  # type: ignore[arg-type]
        created_at=menu.created_at,
    )


@router.get("", response_model=list[MenuResponse])
async def list_menus(
    service: MenuSvc,
    _user: AdminUser,
    cursor: str | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
) -> list[MenuResponse]:
    menus = await service.list_menus(cursor=cursor, limit=limit)
    return [
        MenuResponse(
            id=m.id,
            date=m.date,
            cutoff_time=m.cutoff_time,
            status=m.status,  # type: ignore[arg-type]
            created_at=m.created_at,
        )
        for m in menus
    ]


@router.get("/{menu_id}", response_model=MenuDetailResponse)
async def get_menu(
    menu_id: UUID, service: MenuSvc, _user: AdminUser
) -> MenuDetailResponse:
    menu, items = await service.get_menu_with_items(menu_id)
    return MenuDetailResponse(
        menu=MenuResponse(
            id=menu.id,
            date=menu.date,
            cutoff_time=menu.cutoff_time,
            status=menu.status,  # type: ignore[arg-type]
            created_at=menu.created_at,
        ),
        items=[
            MenuItemResponse(
                id=i.id,
                menu_id=i.menu_id,
                name=i.name,
                description=i.description,
                price=i.price,
                available_count=i.available_count,
            )
            for i in items
        ],
    )


@router.post("/{menu_id}/lock", response_model=MenuResponse)
async def lock_menu(
    menu_id: UUID, service: MenuSvc, _user: AdminUser
) -> MenuResponse:
    menu = await service.lock_menu(menu_id)
    return MenuResponse(
        id=menu.id,
        date=menu.date,
        cutoff_time=menu.cutoff_time,
        status=menu.status,  # type: ignore[arg-type]
        created_at=menu.created_at,
    )


@router.post(
    "/{menu_id}/items",
    response_model=MenuItemResponse,
    status_code=status.HTTP_201_CREATED,
)
async def add_menu_item(
    menu_id: UUID,
    request: CreateMenuItemRequest,
    service: MenuSvc,
    _user: AdminUser,
) -> MenuItemResponse:
    item = await service.add_item(
        menu_id=menu_id,
        name=request.name,
        price=request.price,
        available_count=request.available_count,
        description=request.description,
    )
    return MenuItemResponse(
        id=item.id,
        menu_id=item.menu_id,
        name=item.name,
        description=item.description,
        price=item.price,
        available_count=item.available_count,
    )


@router.patch("/{menu_id}/items/{item_id}", response_model=MenuItemResponse)
async def update_menu_item(
    menu_id: UUID,
    item_id: UUID,
    request: UpdateMenuItemRequest,
    service: MenuSvc,
    _user: AdminUser,
) -> MenuItemResponse:
    item = await service.update_item(
        menu_id=menu_id,
        item_id=item_id,
        name=request.name,
        description=request.description,
        price=request.price,
        available_count=request.available_count,
    )
    return MenuItemResponse(
        id=item.id,
        menu_id=item.menu_id,
        name=item.name,
        description=item.description,
        price=item.price,
        available_count=item.available_count,
    )


@router.delete(
    "/{menu_id}/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT
)
async def delete_menu_item(
    menu_id: UUID,
    item_id: UUID,
    service: MenuSvc,
    _user: AdminUser,
) -> None:
    await service.delete_item(menu_id, item_id)
