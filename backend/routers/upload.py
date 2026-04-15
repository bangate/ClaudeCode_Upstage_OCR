from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile

from services.expense_store import add_expense
from services.ocr_parser import parse_receipt

router = APIRouter()

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".pdf"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
UPLOAD_DIR = Path("uploads")


@router.post("/upload")
async def upload_receipt(file: UploadFile = File(...)):
    """영수증 파일 업로드 → OCR 파싱 → 지출 JSON 반환

    - 지원 형식: JPG, PNG, PDF
    - 최대 크기: 10MB
    """
    # 1. 확장자 검증
    ext = Path(file.filename or "").suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="지원하지 않는 파일 형식입니다. JPG, PNG, PDF 파일만 허용됩니다.",
        )

    # 2. 파일 내용 읽기 + 크기 검증
    file_bytes = await file.read()
    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail="파일 크기가 10MB를 초과합니다.",
        )

    # 3. uploads/ 디렉토리에 저장
    UPLOAD_DIR.mkdir(exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    save_name = f"receipt_{timestamp}{ext}"
    save_path = UPLOAD_DIR / save_name
    save_path.write_bytes(file_bytes)

    # 4. OCR 파싱 실행
    try:
        expense = await parse_receipt(
            file_bytes=file_bytes,
            filename=file.filename or save_name,
            save_path=f"uploads/{save_name}",
        )
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"OCR 파싱 중 오류가 발생했습니다: {str(e)}")

    # 5. expenses.json에 저장
    add_expense(expense)

    return expense
