"""Report routes (Admin)."""
from datetime import date

from fastapi import APIRouter, Query

from src.api.deps.auth import AdminUser
from src.api.deps.services import ReportSvc
from src.domain.models import MonthlyReportResponse

router = APIRouter()


@router.get("/monthly", response_model=MonthlyReportResponse)
async def get_monthly_report(
    service: ReportSvc,
    _user: AdminUser,
    month: int = Query(default_factory=lambda: date.today().month, ge=1, le=12),
    year: int = Query(default_factory=lambda: date.today().year, ge=2020),
) -> MonthlyReportResponse:
    return await service.get_monthly_report(year, month)
