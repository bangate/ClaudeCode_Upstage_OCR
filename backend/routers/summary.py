from fastapi import APIRouter

router = APIRouter()


@router.get("/summary")
async def get_summary():
    """지출 합계 통계 조회 — Phase 3에서 구현"""
    return {"total": 0, "this_month": 0, "by_category": {}}
