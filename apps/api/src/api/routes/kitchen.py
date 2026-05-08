"""Kitchen routes."""
from datetime import date

from fastapi import APIRouter

from src.api.deps.auth import KitchenUser
from src.api.deps.services import OrderSvc
from src.domain.models import KitchenListResponse

router = APIRouter()


@router.get("/today", response_model=KitchenListResponse)
async def get_kitchen_list(
    service: OrderSvc, _user: KitchenUser
) -> KitchenListResponse:
    items = await service.get_kitchen_list()
    return KitchenListResponse(date=date.today(), items=items)
