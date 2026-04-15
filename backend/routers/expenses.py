from fastapi import APIRouter

router = APIRouter()


@router.get("/expenses")
async def get_expenses():
    """지출 목록 조회 — Phase 3에서 구현"""
    return []


@router.delete("/expenses/{expense_id}")
async def delete_expense(expense_id: str):
    """지출 항목 삭제 — Phase 3에서 구현"""
    return {"message": f"delete {expense_id} — coming in Phase 3"}


@router.put("/expenses/{expense_id}")
async def update_expense(expense_id: str):
    """지출 항목 수정 — Phase 3에서 구현"""
    return {"message": f"update {expense_id} — coming in Phase 3"}
