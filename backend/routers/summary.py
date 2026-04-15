from datetime import datetime
from typing import Optional

from fastapi import APIRouter

from services.expense_store import load_expenses

router = APIRouter()


@router.get("/summary")
async def get_summary(month: Optional[str] = None):
    """지출 통계 조회

    - `month` (선택): YYYY-MM 형식. 없으면 현재 월 기준.
    - 반환: 전체 합계 / 이번달 합계 / 조회 월 카테고리별 합계
    """
    expenses = load_expenses()

    now = datetime.now()
    current_month = now.strftime("%Y-%m")
    target_month = month or current_month

    # 전체 합계
    total_amount = sum(e.get("total_amount", 0) for e in expenses)
    total_count = len(expenses)

    # 이번 달 합계 (항상 현재 월 기준)
    this_month = [
        e for e in expenses
        if e.get("receipt_date", "").startswith(current_month)
    ]
    this_month_amount = sum(e.get("total_amount", 0) for e in this_month)
    this_month_count = len(this_month)

    # 조회 월 카테고리별 합계
    target = [
        e for e in expenses
        if e.get("receipt_date", "").startswith(target_month)
    ]
    by_category: dict = {}
    for e in target:
        cat = e.get("category") or "기타"
        by_category[cat] = by_category.get(cat, 0) + e.get("total_amount", 0)

    # 카테고리별 내림차순 정렬
    by_category = dict(
        sorted(by_category.items(), key=lambda x: x[1], reverse=True)
    )

    return {
        "total_amount": total_amount,
        "total_count": total_count,
        "this_month_amount": this_month_amount,
        "this_month_count": this_month_count,
        "month": target_month,
        "month_amount": sum(e.get("total_amount", 0) for e in target),
        "month_count": len(target),
        "by_category": by_category,
    }
