"""Domain models (Pydantic immutable DTOs with camelCase JSON)."""
from datetime import date, datetime, time
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field
from pydantic.alias_generators import to_camel


class CamelModel(BaseModel):
    """Base model: serialize camelCase, accept both cases on input."""

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        str_strip_whitespace=True,
        extra="forbid",
    )


# -------- User --------

UserRole = Literal["admin", "employee", "kitchen"]


class User(CamelModel):
    id: UUID
    email: EmailStr
    role: UserRole
    is_active: bool
    email_verified_at: datetime | None = None
    created_at: datetime
    updated_at: datetime


class UserResponse(CamelModel):
    id: UUID
    email: EmailStr
    role: UserRole
    created_at: datetime


# -------- Auth --------

class RegisterRequest(CamelModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(CamelModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class TokenPair(CamelModel):
    access_token: str
    refresh_token: str
    token_type: str = "Bearer"
    expires_in: int  # seconds


class RefreshRequest(CamelModel):
    refresh_token: str


class AuthResponse(CamelModel):
    user: UserResponse
    tokens: TokenPair


# -------- Menu --------

MenuStatus = Literal["open", "locked"]


class Menu(CamelModel):
    id: UUID
    date: date
    cutoff_time: time
    status: MenuStatus
    created_by: UUID
    created_at: datetime
    updated_at: datetime


class MenuItem(CamelModel):
    id: UUID
    menu_id: UUID
    name: str
    description: str | None = None
    price: Decimal
    available_count: int
    created_at: datetime
    updated_at: datetime


class MenuResponse(CamelModel):
    id: UUID
    date: date
    cutoff_time: time
    status: MenuStatus
    created_at: datetime


class MenuDetailResponse(CamelModel):
    menu: MenuResponse
    items: list["MenuItemResponse"]


class MenuItemResponse(CamelModel):
    id: UUID
    menu_id: UUID
    name: str
    description: str | None = None
    price: Decimal
    available_count: int


class CreateMenuRequest(CamelModel):
    date: date
    cutoff_time: time


class CreateMenuItemRequest(CamelModel):
    name: str = Field(min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=1000)
    price: Decimal = Field(gt=0)
    available_count: int = Field(ge=1)


class UpdateMenuItemRequest(CamelModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=1000)
    price: Decimal | None = Field(default=None, gt=0)
    available_count: int | None = Field(default=None, ge=0)


# -------- Order --------

OrderStatus = Literal["placed", "cancelled"]


class Order(CamelModel):
    id: UUID
    menu_id: UUID
    user_id: UUID
    total_amount: Decimal
    status: OrderStatus
    created_at: datetime
    updated_at: datetime


class OrderItem(CamelModel):
    id: UUID
    order_id: UUID
    menu_item_id: UUID
    quantity: int
    unit_price: Decimal
    created_at: datetime


class OrderItemRequest(CamelModel):
    menu_item_id: UUID
    quantity: int = Field(ge=1, le=10, default=1)


class PlaceOrderRequest(CamelModel):
    items: list[OrderItemRequest] = Field(min_length=1, max_length=50)


class OrderItemResponse(CamelModel):
    id: UUID
    menu_item_id: UUID
    menu_item_name: str
    quantity: int
    unit_price: Decimal


class OrderResponse(CamelModel):
    id: UUID
    menu_id: UUID
    total_amount: Decimal
    status: OrderStatus
    items: list[OrderItemResponse]
    created_at: datetime


class MyOrdersResponse(CamelModel):
    items: list["MyOrderEntry"]
    total_amount: Decimal


class MyOrderEntry(CamelModel):
    date: date
    menu_item_name: str
    quantity: int
    unit_price: Decimal
    created_at: datetime


# -------- Kitchen --------

class KitchenItem(CamelModel):
    menu_item_name: str
    total_quantity: int


class KitchenListResponse(CamelModel):
    date: date
    items: list[KitchenItem]


# -------- Report --------

class EmployeeSpending(CamelModel):
    user_id: UUID
    email: str
    total_amount: Decimal
    order_count: int


class TopItem(CamelModel):
    menu_item_name: str
    total_quantity: int
    total_amount: Decimal


class MonthlyReportResponse(CamelModel):
    per_employee: list[EmployeeSpending]
    top_items: list[TopItem]
    total_portions: int
    total_amount: Decimal


# -------- Today Menu (combined) --------

class TodayMenuResponse(CamelModel):
    menu: MenuResponse | None = None
    items: list[MenuItemResponse] = []
    my_order: OrderResponse | None = None
