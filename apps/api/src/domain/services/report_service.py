"""Report service (Admin)."""
from decimal import Decimal

from src.domain.models import (
    EmployeeSpending,
    MonthlyReportResponse,
    TopItem,
)
from src.infrastructure.repositories.order_repository import OrderRepository


class ReportService:
    def __init__(self, order_repo: OrderRepository):
        self.order_repo = order_repo

    async def get_monthly_report(
        self, year: int, month: int
    ) -> MonthlyReportResponse:
        per_employee_data = await self.order_repo.get_monthly_spending_per_employee(
            year, month
        )
        top_items_data = await self.order_repo.get_top_items(year, month, limit=5)
        total_portions = await self.order_repo.get_total_portions(year, month)

        per_employee = [
            EmployeeSpending(
                user_id=uid,
                email=email,
                total_amount=total,
                order_count=cnt,
            )
            for uid, email, total, cnt in per_employee_data
        ]

        top_items = [
            TopItem(
                menu_item_name=name,
                total_quantity=qty,
                total_amount=amount,
            )
            for name, qty, amount in top_items_data
        ]

        total_amount = sum(
            (e.total_amount for e in per_employee), Decimal("0")
        )

        return MonthlyReportResponse(
            per_employee=per_employee,
            top_items=top_items,
            total_portions=total_portions,
            total_amount=total_amount,
        )
