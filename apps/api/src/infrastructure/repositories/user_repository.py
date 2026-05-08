"""User repository."""
from datetime import datetime
from uuid import UUID

from sqlalchemy import Boolean, DateTime, String, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column

from src.domain.models import User
from src.infrastructure.db import Base


class UserModel(Base):
    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String, nullable=False)
    password_hash: Mapped[str] = mapped_column(String, nullable=False)
    role: Mapped[str] = mapped_column(String, nullable=False, default="employee")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    email_verified_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )


def _to_domain(model: UserModel) -> User:
    return User(
        id=model.id,
        email=model.email,
        role=model.role,  # type: ignore[arg-type]
        is_active=model.is_active,
        email_verified_at=model.email_verified_at,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


class UserRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get(self, id: UUID) -> User | None:
        result = await self.db.execute(
            select(UserModel).where(UserModel.id == id, UserModel.deleted_at.is_(None))
        )
        model = result.scalar_one_or_none()
        return _to_domain(model) if model else None

    async def get_by_email(self, email: str) -> User | None:
        result = await self.db.execute(
            select(UserModel).where(
                UserModel.email == email, UserModel.deleted_at.is_(None)
            )
        )
        model = result.scalar_one_or_none()
        return _to_domain(model) if model else None

    async def get_with_password(self, id: UUID) -> dict | None:
        """Internal: returns dict with password_hash for auth flow only."""
        result = await self.db.execute(
            select(UserModel).where(UserModel.id == id, UserModel.deleted_at.is_(None))
        )
        model = result.scalar_one_or_none()
        if not model:
            return None
        return {"password_hash": model.password_hash}

    async def create(
        self, id: UUID, email: str, password_hash: str, role: str = "employee"
    ) -> User:
        now = datetime.utcnow()
        model = UserModel(
            id=id,
            email=email,
            password_hash=password_hash,
            role=role,
            is_active=True,
            created_at=now,
            updated_at=now,
        )
        self.db.add(model)
        await self.db.flush()
        return _to_domain(model)
