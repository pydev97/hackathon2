"""Menu and MenuItem repository."""
from datetime import date, datetime, time, timezone
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import Date, DateTime, ForeignKey, Integer, Numeric, String, Time, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.domain.models import Menu, MenuItem
from src.infrastructure.db import Base


class MenuItemModel(Base):
    __tablename__ = "menu_items"

    id: Mapped[UUID] = mapped_column(primary_key=True)
    menu_id: Mapped[UUID] = mapped_column(ForeignKey("menus.id"), nullable=False)
    name: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str | None] = mapped_column(String, nullable=True)
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    available_count: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )


class MenuModel(Base):
    __tablename__ = "menus"

    id: Mapped[UUID] = mapped_column(primary_key=True)
    date: Mapped[date] = mapped_column(Date, nullable=False)
    cutoff_time: Mapped[time] = mapped_column(Time(timezone=True), nullable=False)
    status: Mapped[str] = mapped_column(String, nullable=False, default="open")
    created_by: Mapped[UUID] = mapped_column(nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    items: Mapped[list[MenuItemModel]] = relationship(
        MenuItemModel, foreign_keys=[MenuItemModel.menu_id], lazy="selectin"
    )


def _menu_to_domain(model: MenuModel) -> Menu:
    return Menu(
        id=model.id,
        date=model.date,
        cutoff_time=model.cutoff_time,
        status=model.status,  # type: ignore[arg-type]
        created_by=model.created_by,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


def _item_to_domain(model: MenuItemModel) -> MenuItem:
    return MenuItem(
        id=model.id,
        menu_id=model.menu_id,
        name=model.name,
        description=model.description,
        price=model.price,
        available_count=model.available_count,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


class MenuRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get(self, menu_id: UUID) -> Menu | None:
        result = await self.db.execute(
            select(MenuModel).where(
                MenuModel.id == menu_id, MenuModel.deleted_at.is_(None)
            )
        )
        model = result.scalar_one_or_none()
        return _menu_to_domain(model) if model else None

    async def get_by_date(self, menu_date: date) -> Menu | None:
        result = await self.db.execute(
            select(MenuModel).where(
                MenuModel.date == menu_date, MenuModel.deleted_at.is_(None)
            )
        )
        model = result.scalar_one_or_none()
        return _menu_to_domain(model) if model else None

    async def list_menus(
        self, *, cursor: datetime | None = None, limit: int = 20
    ) -> list[Menu]:
        stmt = (
            select(MenuModel)
            .where(MenuModel.deleted_at.is_(None))
            .order_by(MenuModel.date.desc())
            .limit(limit)
        )
        if cursor:
            stmt = stmt.where(MenuModel.created_at < cursor)
        result = await self.db.execute(stmt)
        return [_menu_to_domain(m) for m in result.scalars().all()]

    async def create(
        self, menu_date: date, cutoff_time: time, created_by: UUID
    ) -> Menu:
        now = datetime.utcnow()
        # Ensure cutoff_time has timezone info for TIMETZ column
        if cutoff_time.tzinfo is None:
            cutoff_time = cutoff_time.replace(tzinfo=timezone.utc)
        model = MenuModel(
            id=uuid4(),
            date=menu_date,
            cutoff_time=cutoff_time,
            status="open",
            created_by=created_by,
            created_at=now,
            updated_at=now,
        )
        self.db.add(model)
        await self.db.flush()
        return _menu_to_domain(model)

    async def lock_menu(self, menu_id: UUID) -> None:
        await self.db.execute(
            update(MenuModel)
            .where(MenuModel.id == menu_id)
            .values(status="locked")
        )

    async def lock_open_menus_past_cutoff(self, now_date: date, now_time: time) -> int:
        """Lock all open menus whose cutoff has passed. Returns count."""
        result = await self.db.execute(
            update(MenuModel)
            .where(
                MenuModel.status == "open",
                MenuModel.deleted_at.is_(None),
                MenuModel.date <= now_date,
                MenuModel.cutoff_time <= now_time,
            )
            .values(status="locked")
        )
        return result.rowcount  # type: ignore[return-value]


class MenuItemRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get(self, item_id: UUID) -> MenuItem | None:
        result = await self.db.execute(
            select(MenuItemModel).where(
                MenuItemModel.id == item_id, MenuItemModel.deleted_at.is_(None)
            )
        )
        model = result.scalar_one_or_none()
        return _item_to_domain(model) if model else None

    async def list_by_menu(self, menu_id: UUID) -> list[MenuItem]:
        result = await self.db.execute(
            select(MenuItemModel).where(
                MenuItemModel.menu_id == menu_id,
                MenuItemModel.deleted_at.is_(None),
            )
        )
        return [_item_to_domain(m) for m in result.scalars().all()]

    async def get_by_ids_for_update(self, item_ids: list[UUID]) -> list[MenuItemModel]:
        """Get menu items with FOR UPDATE lock for concurrency control."""
        result = await self.db.execute(
            select(MenuItemModel)
            .where(
                MenuItemModel.id.in_(item_ids),
                MenuItemModel.deleted_at.is_(None),
            )
            .with_for_update()
        )
        return list(result.scalars().all())

    async def create(
        self,
        menu_id: UUID,
        name: str,
        price: Decimal,
        available_count: int,
        description: str | None = None,
    ) -> MenuItem:
        now = datetime.utcnow()
        model = MenuItemModel(
            id=uuid4(),
            menu_id=menu_id,
            name=name,
            description=description,
            price=price,
            available_count=available_count,
            created_at=now,
            updated_at=now,
        )
        self.db.add(model)
        await self.db.flush()
        return _item_to_domain(model)

    async def update(self, item_id: UUID, **fields: object) -> None:
        await self.db.execute(
            update(MenuItemModel)
            .where(MenuItemModel.id == item_id)
            .values(**fields)
        )

    async def soft_delete(self, item_id: UUID) -> None:
        await self.db.execute(
            update(MenuItemModel)
            .where(MenuItemModel.id == item_id)
            .values(deleted_at=datetime.utcnow())
        )

    async def decrement_available(self, item_id: UUID, quantity: int) -> None:
        """Atomic decrement. DB CHECK constraint prevents going below 0."""
        await self.db.execute(
            update(MenuItemModel)
            .where(MenuItemModel.id == item_id)
            .values(available_count=MenuItemModel.available_count - quantity)
        )

    async def increment_available(self, item_id: UUID, quantity: int) -> None:
        """Restore available count on cancel."""
        await self.db.execute(
            update(MenuItemModel)
            .where(MenuItemModel.id == item_id)
            .values(available_count=MenuItemModel.available_count + quantity)
        )

    async def count_orders_for_item(self, item_id: UUID) -> int:
        """Count placed orders for this item (for validation when reducing available_count)."""
        from src.infrastructure.repositories.order_repository import OrderItemModel, OrderModel

        result = await self.db.execute(
            select(OrderItemModel.quantity)
            .join(OrderModel, OrderItemModel.order_id == OrderModel.id)
            .where(
                OrderItemModel.menu_item_id == item_id,
                OrderModel.status == "placed",
                OrderModel.deleted_at.is_(None),
            )
        )
        return sum(row[0] for row in result.all())
