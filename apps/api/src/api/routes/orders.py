"""Order routes (Employee)."""
from datetime import date
from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Query, status

from src.api.deps.auth import CurrentUser, EmployeeUser
from src.api.deps.services import OrderSvc
from src.domain.models import (
    MyOrderEntry,
    MyOrdersResponse,
    OrderResponse,
    PlaceOrderRequest,
    TodayMenuResponse,
)

router = APIRouter()


@router.get("/menus/today", response_model=TodayMenuResponse)
async def get_today_menu(
    service: OrderSvc, user: CurrentUser
) -> TodayMenuResponse:
    return await service.get_today_menu(user)


@router.post("", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
async def place_order(
    request: PlaceOrderRequest, service: OrderSvc, user: EmployeeUser
) -> OrderResponse:
    return await service.place_order(request, user)


@router.post("/{order_id}/cancel", response_model=OrderResponse)
async def cancel_order(
    order_id: UUID, service: OrderSvc, user: EmployeeUser
) -> OrderResponse:
    return await service.cancel_order(order_id, user)


@router.get("/my", response_model=MyOrdersResponse)
async def get_my_orders(
    service: OrderSvc,
    user: EmployeeUser,
    month: int = Query(default_factory=lambda: date.today().month, ge=1, le=12),
    year: int = Query(default_factory=lambda: date.today().year, ge=2020),
) -> MyOrdersResponse:
    entries = await service.get_my_orders(user, year, month)
    total = sum(
        (Decimal(str(e.unit_price)) * e.quantity for e in entries), Decimal("0")
    )
    return MyOrdersResponse(items=entries, total_amount=total)
