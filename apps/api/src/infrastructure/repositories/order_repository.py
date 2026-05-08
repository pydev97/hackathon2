"""Order and OrderItem repository."""
from datetime import datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, String, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.domain.models import Order, OrderItem
from src.infrastructure.db import Base
from src.infrastructure.repositories.menu_repository import MenuItemModel


class OrderItemModel(Base):
    __tablename__ = "order_items"

    id: Mapped[UUID] = mapped_column(primary_key=True)
    order_id: Mapped[UUID] = mapped_column(ForeignKey("orders.id"), nullable=False)
    menu_item_id: Mapped[UUID] = mapped_column(ForeignKey("menu_items.id"), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class OrderModel(Base):
    __tablename__ = "orders"

    id: Mapped[UUID] = mapped_column(primary_key=True)
    menu_id: Mapped[UUID] = mapped_column(nullable=False)
    user_id: Mapped[UUID] = mapped_column(nullable=False)
    total_amount: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), nullable=False, default=Decimal("0")
    )
    status: Mapped[str] = mapped_column(String, nullable=False, default="placed")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    items: Mapped[list[OrderItemModel]] = relationship(
        OrderItemModel, foreign_keys=[OrderItemModel.order_id], lazy="selectin"
    )


def _order_to_domain(model: OrderModel) -> Order:
    return Order(
        id=model.id,
        menu_id=model.menu_id,
        user_id=model.user_id,
        total_amount=model.total_amount,
        status=model.status,  # type: ignore[arg-type]
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


def _item_to_domain(model: OrderItemModel) -> OrderItem:
    return OrderItem(
        id=model.id,
        order_id=model.order_id,
        menu_item_id=model.menu_item_id,
        quantity=model.quantity,
        unit_price=model.unit_price,
        created_at=model.created_at,
    )


class OrderRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get(self, order_id: UUID) -> Order | None:
        result = await self.db.execute(
            select(OrderModel).where(
                OrderModel.id == order_id, OrderModel.deleted_at.is_(None)
            )
        )
        model = result.scalar_one_or_none()
        return _order_to_domain(model) if model else None

    async def get_with_items(self, order_id: UUID) -> tuple[Order, list[OrderItem]] | None:
        result = await self.db.execute(
            select(OrderModel).where(
                OrderModel.id == order_id, OrderModel.deleted_at.is_(None)
            )
        )
        model = result.scalar_one_or_none()
        if not model:
            return None
        order = _order_to_domain(model)
        items = [_item_to_domain(i) for i in model.items]
        return order, items

    async def get_for_update(self, order_id: UUID) -> OrderModel | None:
        result = await self.db.execute(
            select(OrderModel)
            .where(OrderModel.id == order_id, OrderModel.deleted_at.is_(None))
            .with_for_update()
        )
        return result.scalar_one_or_none()

    async def get_placed_by_user_and_menu(
        self, user_id: UUID, menu_id: UUID
    ) -> Order | None:
        result = await self.db.execute(
            select(OrderModel).where(
                OrderModel.user_id == user_id,
                OrderModel.menu_id == menu_id,
                OrderModel.status == "placed",
                OrderModel.deleted_at.is_(None),
            )
        )
        model = result.scalar_one_or_none()
        return _order_to_domain(model) if model else None

    async def get_placed_by_user_and_menu_with_items(
        self, user_id: UUID, menu_id: UUID
    ) -> tuple[Order, list[OrderItem]] | None:
        result = await self.db.execute(
            select(OrderModel).where(
                OrderModel.user_id == user_id,
                OrderModel.menu_id == menu_id,
                OrderModel.status == "placed",
                OrderModel.deleted_at.is_(None),
            )
        )
        model = result.scalar_one_or_none()
        if not model:
            return None
        order = _order_to_domain(model)
        items = [_item_to_domain(i) for i in model.items]
        return order, items

    async def create(
        self,
        menu_id: UUID,
        user_id: UUID,
        total_amount: Decimal,
        items: list[tuple[UUID, int, Decimal]],
    ) -> tuple[Order, list[OrderItem]]:
        """Create order with items. items = [(menu_item_id, quantity, unit_price)]."""
        now = datetime.utcnow()
        order_id = uuid4()
        order_model = OrderModel(
            id=order_id,
            menu_id=menu_id,
            user_id=user_id,
            total_amount=total_amount,
            status="placed",
            created_at=now,
            updated_at=now,
        )
        self.db.add(order_model)
        await self.db.flush()

        item_models = []
        for menu_item_id, quantity, unit_price in items:
            item_model = OrderItemModel(
                id=uuid4(),
                order_id=order_id,
                menu_item_id=menu_item_id,
                quantity=quantity,
                unit_price=unit_price,
                created_at=now,
            )
            self.db.add(item_model)
            item_models.append(item_model)

        await self.db.flush()

        order = _order_to_domain(order_model)
        order_items = [_item_to_domain(m) for m in item_models]
        return order, order_items

    async def cancel(self, order_id: UUID) -> None:
        await self.db.execute(
            update(OrderModel)
            .where(OrderModel.id == order_id)
            .values(status="cancelled")
        )

    async def list_by_user_month(
        self, user_id: UUID, year: int, month: int
    ) -> list[OrderModel]:
        """Get all placed orders for a user in a given month (with items eager loaded)."""
        from sqlalchemy import extract

        result = await self.db.execute(
            select(OrderModel)
            .where(
                OrderModel.user_id == user_id,
                OrderModel.status == "placed",
                OrderModel.deleted_at.is_(None),
                extract("year", OrderModel.created_at) == year,
                extract("month", OrderModel.created_at) == month,
            )
            .order_by(OrderModel.created_at.desc())
        )
        return list(result.scalars().all())

    async def get_kitchen_summary(self, menu_id: UUID) -> list[tuple[str, int]]:
        """Group orders by menu item name with total quantity for kitchen view."""
        result = await self.db.execute(
            select(
                MenuItemModel.name,
                func.sum(OrderItemModel.quantity).label("total_qty"),
            )
            .join(OrderModel, OrderItemModel.order_id == OrderModel.id)
            .join(MenuItemModel, OrderItemModel.menu_item_id == MenuItemModel.id)
            .where(
                OrderModel.menu_id == menu_id,
                OrderModel.status == "placed",
                OrderModel.deleted_at.is_(None),
            )
            .group_by(MenuItemModel.name)
            .order_by(func.sum(OrderItemModel.quantity).desc())
        )
        return [(row[0], row[1]) for row in result.all()]

    async def get_monthly_spending_per_employee(
        self, year: int, month: int
    ) -> list[tuple[UUID, str, Decimal, int]]:
        """Returns (user_id, email, total_amount, order_count) per employee."""
        from sqlalchemy import extract

        from src.infrastructure.repositories.user_repository import UserModel

        result = await self.db.execute(
            select(
                OrderModel.user_id,
                UserModel.email,
                func.sum(OrderModel.total_amount).label("total"),
                func.count(OrderModel.id).label("cnt"),
            )
            .join(UserModel, OrderModel.user_id == UserModel.id)
            .where(
                OrderModel.status == "placed",
                OrderModel.deleted_at.is_(None),
                extract("year", OrderModel.created_at) == year,
                extract("month", OrderModel.created_at) == month,
            )
            .group_by(OrderModel.user_id, UserModel.email)
            .order_by(func.sum(OrderModel.total_amount).desc())
        )
        return [(row[0], row[1], row[2], row[3]) for row in result.all()]

    async def get_top_items(
        self, year: int, month: int, limit: int = 5
    ) -> list[tuple[str, int, Decimal]]:
        """Returns (item_name, total_qty, total_amount) top ordered items."""
        from sqlalchemy import extract

        result = await self.db.execute(
            select(
                MenuItemModel.name,
                func.sum(OrderItemModel.quantity).label("total_qty"),
                func.sum(OrderItemModel.quantity * OrderItemModel.unit_price).label(
                    "total_amount"
                ),
            )
            .join(OrderModel, OrderItemModel.order_id == OrderModel.id)
            .join(MenuItemModel, OrderItemModel.menu_item_id == MenuItemModel.id)
            .where(
                OrderModel.status == "placed",
                OrderModel.deleted_at.is_(None),
                extract("year", OrderModel.created_at) == year,
                extract("month", OrderModel.created_at) == month,
            )
            .group_by(MenuItemModel.name)
            .order_by(func.sum(OrderItemModel.quantity).desc())
            .limit(limit)
        )
        return [(row[0], row[1], row[2]) for row in result.all()]

    async def get_total_portions(self, year: int, month: int) -> int:
        from sqlalchemy import extract

        result = await self.db.execute(
            select(func.coalesce(func.sum(OrderItemModel.quantity), 0))
            .join(OrderModel, OrderItemModel.order_id == OrderModel.id)
            .where(
                OrderModel.status == "placed",
                OrderModel.deleted_at.is_(None),
                extract("year", OrderModel.created_at) == year,
                extract("month", OrderModel.created_at) == month,
            )
        )
        return result.scalar_one()  # type: ignore[return-value]
