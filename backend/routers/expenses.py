from typing import List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from services.expense_store import delete_expense, load_expenses, update_expense

router = APIRouter()


class ExpenseItem(BaseModel):
    name: str
    quantity: int = 1
    unit_price: int = 0
    total_price: int = 0


class ExpenseUpdate(BaseModel):
    """PUT /api/expenses/{id} 요청 바디 — 모든 필드 선택적"""
    store_name: Optional[str] = None
    receipt_date: Optional[str] = None
    receipt_time: Optional[str] = None
    category: Optional[str] = None
    items: Optional[List[ExpenseItem]] = None
    subtotal: Optional[int] = None
    discount: Optional[int] = None
    tax: Optional[int] = None
    total_amount: Optional[int] = None
    payment_method: Optional[str] = None


@router.get("/expenses")
async def get_expenses(
    from_date: Optional[str] = None,
    to_date: Optional[str] = None,
):
    """지출 목록 조회

    - `from`: 시작일 (YYYY-MM-DD, 포함)
    - `to`: 종료일 (YYYY-MM-DD, 포함)
    - 둘 다 없으면 전체 반환
    """
    expenses = load_expenses()

    if from_date:
        expenses = [e for e in expenses if e.get("receipt_date", "") >= from_date]
    if to_date:
        expenses = [e for e in expenses if e.get("receipt_date", "") <= to_date]

    # 최신 날짜 우선 정렬
    expenses.sort(key=lambda e: e.get("receipt_date", ""), reverse=True)
    return expenses


@router.delete("/expenses/{expense_id}")
async def delete_expense_endpoint(expense_id: str):
    """지출 항목 삭제

    - 성공: `{"message": "삭제되었습니다", "id": "<id>"}`
    - 없는 ID: 404
    """
    success = delete_expense(expense_id)
    if not success:
        raise HTTPException(status_code=404, detail="해당 지출 항목을 찾을 수 없습니다.")
    return {"message": "삭제되었습니다.", "id": expense_id}


@router.put("/expenses/{expense_id}")
async def update_expense_endpoint(expense_id: str, body: ExpenseUpdate):
    """지출 항목 수정 (부분 업데이트)

    - 전달된 필드만 수정, 나머지는 유지
    - id / created_at / raw_image_path 는 수정 불가
    - 없는 ID: 404
    """
    updates = body.model_dump(exclude_none=True)
    if not updates:
        raise HTTPException(status_code=400, detail="수정할 필드가 없습니다.")

    # items는 dict 리스트로 변환
    if "items" in updates:
        updates["items"] = [item.model_dump() for item in (body.items or [])]

    updated = update_expense(expense_id, updates)
    if updated is None:
        raise HTTPException(status_code=404, detail="해당 지출 항목을 찾을 수 없습니다.")
    return updated
