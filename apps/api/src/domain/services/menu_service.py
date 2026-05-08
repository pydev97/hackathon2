"""Menu management service (Admin)."""
from datetime import date, time
from decimal import Decimal
from uuid import UUID

from src.domain.exceptions import (
    AvailableCountBelowOrdersError,
    ForbiddenError,
    MenuDateExistsError,
    MenuItemNotFoundError,
    MenuLockedError,
    MenuNotFoundError,
)
from src.domain.models import Menu, MenuItem
from src.infrastructure.repositories.menu_repository import (
    MenuItemRepository,
    MenuRepository,
)


class MenuService:
    def __init__(
        self,
        menu_repo: MenuRepository,
        item_repo: MenuItemRepository,
    ):
        self.menu_repo = menu_repo
        self.item_repo = item_repo

    async def create_menu(
        self, menu_date: date, cutoff_time: time, created_by: UUID
    ) -> Menu:
        existing = await self.menu_repo.get_by_date(menu_date)
        if existing:
            raise MenuDateExistsError(
                f"Menu for {menu_date} already exists",
                details={"date": str(menu_date)},
            )
        return await self.menu_repo.create(menu_date, cutoff_time, created_by)

    async def get_menu(self, menu_id: UUID) -> Menu:
        menu = await self.menu_repo.get(menu_id)
        if not menu:
            raise MenuNotFoundError("Menu not found", details={"menuId": str(menu_id)})
        return menu

    async def get_menu_with_items(
        self, menu_id: UUID
    ) -> tuple[Menu, list[MenuItem]]:
        menu = await self.get_menu(menu_id)
        items = await self.item_repo.list_by_menu(menu_id)
        return menu, items

    async def list_menus(self, cursor: str | None = None, limit: int = 20) -> list[Menu]:
        from datetime import datetime

        cursor_dt = datetime.fromisoformat(cursor) if cursor else None
        return await self.menu_repo.list_menus(cursor=cursor_dt, limit=limit)

    async def lock_menu(self, menu_id: UUID) -> Menu:
        menu = await self.get_menu(menu_id)
        if menu.status == "locked":
            raise MenuLockedError("Menu is already locked")
        await self.menu_repo.lock_menu(menu_id)
        return await self.get_menu(menu_id)

    async def add_item(
        self,
        menu_id: UUID,
        name: str,
        price: Decimal,
        available_count: int,
        description: str | None = None,
    ) -> MenuItem:
        menu = await self.get_menu(menu_id)
        if menu.status == "locked":
            raise MenuLockedError("Cannot add items to a locked menu")
        return await self.item_repo.create(
            menu_id=menu_id,
            name=name,
            price=price,
            available_count=available_count,
            description=description,
        )

    async def update_item(
        self, menu_id: UUID, item_id: UUID, **fields: object
    ) -> MenuItem:
        menu = await self.get_menu(menu_id)
        if menu.status == "locked":
            raise MenuLockedError("Cannot modify items in a locked menu")

        item = await self.item_repo.get(item_id)
        if not item or item.menu_id != menu_id:
            raise MenuItemNotFoundError("Menu item not found")

        # Check available_count reduction doesn't go below current orders
        new_count = fields.get("available_count")
        if new_count is not None:
            current_orders = await self.item_repo.count_orders_for_item(item_id)
            if new_count < current_orders:
                raise AvailableCountBelowOrdersError(
                    f"Cannot reduce to {new_count}, {current_orders} orders already placed",
                    details={"currentOrders": current_orders, "requestedCount": new_count},
                )

        # Filter out None values
        update_fields = {k: v for k, v in fields.items() if v is not None}
        if update_fields:
            await self.item_repo.update(item_id, **update_fields)

        return await self.item_repo.get(item_id)  # type: ignore[return-value]

    async def delete_item(self, menu_id: UUID, item_id: UUID) -> None:
        menu = await self.get_menu(menu_id)
        if menu.status == "locked":
            raise MenuLockedError("Cannot delete items from a locked menu")

        item = await self.item_repo.get(item_id)
        if not item or item.menu_id != menu_id:
            raise MenuItemNotFoundError("Menu item not found")

        await self.item_repo.soft_delete(item_id)
