"""Order service: place and cancel orders."""
import structlog
from datetime import date
from decimal import Decimal
from uuid import UUID

from src.domain.exceptions import (
    AlreadyOrderedError,
    DuplicateItemsError,
    ForbiddenError,
    ItemNotInMenuError,
    ItemSoldOutError,
    MenuLockedCannotCancelError,
    MenuLockedError,
    NoMenuTodayError,
    OrderAlreadyCancelledError,
    OrderNotFoundError,
)
from src.domain.models import (
    KitchenItem,
    MenuItem,
    MenuItemResponse,
    MyOrderEntry,
    Order,
    OrderItem,
    OrderItemResponse,
    OrderResponse,
    PlaceOrderRequest,
    TodayMenuResponse,
    MenuResponse,
    User,
)
from src.infrastructure.repositories.audit_log_repository import AuditLogRepository
from src.infrastructure.repositories.menu_repository import (
    MenuItemRepository,
    MenuRepository,
)
from src.infrastructure.repositories.order_repository import OrderRepository

logger = structlog.get_logger()


class OrderService:
    def __init__(
        self,
        menu_repo: MenuRepository,
        item_repo: MenuItemRepository,
        order_repo: OrderRepository,
        audit_repo: AuditLogRepository,
    ):
        self.menu_repo = menu_repo
        self.item_repo = item_repo
        self.order_repo = order_repo
        self.audit_repo = audit_repo

    async def get_today_menu(self, user: User) -> TodayMenuResponse:
        """Get today's menu with items and user's current order if any."""
        from datetime import date

        today = date.today()
        menu = await self.menu_repo.get_by_date(today)
        if not menu:
            return TodayMenuResponse()

        items = await self.item_repo.list_by_menu(menu.id)
        item_responses = [
            MenuItemResponse(
                id=i.id,
                menu_id=i.menu_id,
                name=i.name,
                description=i.description,
                price=i.price,
                available_count=i.available_count,
            )
            for i in items
        ]

        menu_response = MenuResponse(
            id=menu.id,
            date=menu.date,
            cutoff_time=menu.cutoff_time,
            status=menu.status,  # type: ignore[arg-type]
            created_at=menu.created_at,
        )

        # Get user's existing order for this menu
        my_order = None
        if user.role == "employee":
            order_data = await self.order_repo.get_placed_by_user_and_menu_with_items(
                user.id, menu.id
            )
            if order_data:
                order, order_items = order_data
                my_order = await self._build_order_response(order, order_items, items)

        return TodayMenuResponse(
            menu=menu_response,
            items=item_responses,
            my_order=my_order,
        )

    async def place_order(
        self, request: PlaceOrderRequest, user: User
    ) -> OrderResponse:
        """Place an order for today's menu. Full concurrency-safe flow."""
        today = date.today()

        # Load today's menu
        menu = await self.menu_repo.get_by_date(today)
        if not menu:
            raise NoMenuTodayError("No menu available today")

        if menu.status == "locked":
            raise MenuLockedError("Menu is locked, ordering is closed")

        # Check no existing order
        existing = await self.order_repo.get_placed_by_user_and_menu(user.id, menu.id)
        if existing:
            raise AlreadyOrderedError("You already have an order for today's menu")

        # Validate no duplicate items in request
        item_ids = [item.menu_item_id for item in request.items]
        if len(item_ids) != len(set(item_ids)):
            raise DuplicateItemsError("Duplicate items in order")

        # Lock menu items FOR UPDATE
        locked_items = await self.item_repo.get_by_ids_for_update(item_ids)

        # Validate all items exist and belong to this menu
        locked_map = {item.id: item for item in locked_items}
        for req_item in request.items:
            db_item = locked_map.get(req_item.menu_item_id)
            if not db_item:
                raise ItemNotInMenuError(
                    "Menu item not found",
                    details={"menuItemId": str(req_item.menu_item_id)},
                )
            if db_item.menu_id != menu.id:
                raise ItemNotInMenuError(
                    "Item does not belong to today's menu",
                    details={"menuItemId": str(req_item.menu_item_id)},
                )

        # Check available count
        for req_item in request.items:
            db_item = locked_map[req_item.menu_item_id]
            if db_item.available_count < req_item.quantity:
                raise ItemSoldOutError(
                    f"'{db_item.name}' is sold out or insufficient",
                    details={
                        "menuItemId": str(req_item.menu_item_id),
                        "itemName": db_item.name,
                        "available": db_item.available_count,
                        "requested": req_item.quantity,
                    },
                )

        # Calculate total
        order_items_data: list[tuple[UUID, int, Decimal]] = []
        total = Decimal("0")
        for req_item in request.items:
            db_item = locked_map[req_item.menu_item_id]
            unit_price = db_item.price
            total += unit_price * req_item.quantity
            order_items_data.append((req_item.menu_item_id, req_item.quantity, unit_price))

        # Persist order + items
        order, order_items = await self.order_repo.create(
            menu_id=menu.id,
            user_id=user.id,
            total_amount=total,
            items=order_items_data,
        )

        # Decrement available counts
        for req_item in request.items:
            await self.item_repo.decrement_available(req_item.menu_item_id, req_item.quantity)

        # Audit log
        await self.audit_repo.log(
            user_id=user.id,
            action="order_placed",
            entity_type="order",
            entity_id=order.id,
            details={
                "menuId": str(menu.id),
                "items": [
                    {"menuItemId": str(i.menu_item_id), "quantity": i.quantity}
                    for i in order_items
                ],
                "total": str(total),
            },
        )

        logger.info(
            "order_placed",
            order_id=str(order.id),
            user_id=str(user.id),
            total=str(total),
        )

        # Build response
        menu_items = await self.item_repo.list_by_menu(menu.id)
        return await self._build_order_response(order, order_items, menu_items)

    async def cancel_order(self, order_id: UUID, user: User) -> OrderResponse:
        """Cancel an order. Restores available counts."""
        # Load order with items
        order_data = await self.order_repo.get_with_items(order_id)
        if not order_data:
            raise OrderNotFoundError("Order not found")

        order, order_items = order_data

        # Ownership check
        if order.user_id != user.id:
            raise ForbiddenError("Cannot cancel another user's order")

        if order.status == "cancelled":
            raise OrderAlreadyCancelledError("Order is already cancelled")

        # Check menu is still open
        menu = await self.menu_repo.get(order.menu_id)
        if not menu or menu.status == "locked":
            raise MenuLockedCannotCancelError(
                "Cannot cancel order, menu is locked"
            )

        # Lock order + menu items FOR UPDATE
        order_model = await self.order_repo.get_for_update(order_id)
        if not order_model:
            raise OrderNotFoundError("Order not found")

        # Re-check status after lock
        if order_model.status == "cancelled":
            raise OrderAlreadyCancelledError("Order is already cancelled")

        item_ids = [i.menu_item_id for i in order_items]
        await self.item_repo.get_by_ids_for_update(item_ids)

        # Cancel + restore counts
        await self.order_repo.cancel(order_id)
        for item in order_items:
            await self.item_repo.increment_available(item.menu_item_id, item.quantity)

        # Audit log
        await self.audit_repo.log(
            user_id=user.id,
            action="order_cancelled",
            entity_type="order",
            entity_id=order_id,
            details={
                "items": [
                    {"menuItemId": str(i.menu_item_id), "quantity": i.quantity}
                    for i in order_items
                ],
            },
        )

        logger.info("order_cancelled", order_id=str(order_id), user_id=str(user.id))

        # Return updated order
        updated = await self.order_repo.get_with_items(order_id)
        if not updated:
            raise OrderNotFoundError("Order not found after cancel")
        updated_order, updated_items = updated
        menu_items = await self.item_repo.list_by_menu(order.menu_id)
        return await self._build_order_response(updated_order, updated_items, menu_items)

    async def get_my_orders(
        self, user: User, year: int, month: int
    ) -> list[MyOrderEntry]:
        """Get employee's orders for a given month."""
        order_models = await self.order_repo.list_by_user_month(user.id, year, month)

        entries: list[MyOrderEntry] = []
        for order_model in order_models:
            menu = await self.menu_repo.get(order_model.menu_id)
            menu_date = menu.date if menu else date.today()
            for item_model in order_model.items:
                menu_item = await self.item_repo.get(item_model.menu_item_id)
                entries.append(
                    MyOrderEntry(
                        date=menu_date,
                        menu_item_name=menu_item.name if menu_item else "Unknown",
                        quantity=item_model.quantity,
                        unit_price=item_model.unit_price,
                        created_at=order_model.created_at,
                    )
                )
        return entries

    async def get_kitchen_list(self) -> list[KitchenItem]:
        """Get today's cooking list grouped by item."""
        today = date.today()
        menu = await self.menu_repo.get_by_date(today)
        if not menu:
            return []

        summary = await self.order_repo.get_kitchen_summary(menu.id)
        return [
            KitchenItem(menu_item_name=name, total_quantity=qty)
            for name, qty in summary
        ]

    async def _build_order_response(
        self,
        order: Order,
        order_items: list[OrderItem],
        menu_items: list[MenuItem],
    ) -> OrderResponse:
        """Build OrderResponse with item names resolved."""
        item_name_map = {mi.id: mi.name for mi in menu_items}
        return OrderResponse(
            id=order.id,
            menu_id=order.menu_id,
            total_amount=order.total_amount,
            status=order.status,  # type: ignore[arg-type]
            items=[
                OrderItemResponse(
                    id=oi.id,
                    menu_item_id=oi.menu_item_id,
                    menu_item_name=item_name_map.get(oi.menu_item_id, "Unknown"),
                    quantity=oi.quantity,
                    unit_price=oi.unit_price,
                )
                for oi in order_items
            ],
            created_at=order.created_at,
        )
