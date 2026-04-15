from fastapi import APIRouter

router = APIRouter()


@router.post("/upload")
async def upload_receipt():
    """영수증 파일 업로드 및 OCR 파싱 — Phase 2에서 구현"""
    return {"message": "upload endpoint — coming in Phase 2"}
