import asyncio
import os
import uuid
from datetime import datetime, timezone

import requests
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_upstage import ChatUpstage

UPSTAGE_OCR_URL = "https://api.upstage.ai/v1/document-digitization"

PARSE_SYSTEM = (
    "당신은 한국 영수증 OCR 텍스트를 분석하여 정확한 JSON 데이터로 변환하는 전문가입니다. "
    "반드시 유효한 JSON 객체만 반환하세요. 마크다운 코드블록 없이 순수 JSON만 출력하세요."
)

PARSE_HUMAN = """\
아래 영수증 OCR 텍스트를 분석하여 JSON 형식으로 추출하세요.

영수증 텍스트:
{ocr_text}

반환할 JSON 형식 (모든 키 포함):
{{
  "store_name": "가게명 (필수, 없으면 '알 수 없음')",
  "receipt_date": "YYYY-MM-DD (필수, 날짜 미확인 시 오늘 날짜)",
  "receipt_time": "HH:MM 또는 null",
  "category": "식료품|외식|카페|편의점|의류|가구/인테리어|엔터테인먼트|의료|교통|생활용품|기타",
  "items": [
    {{"name": "품목명", "quantity": 1, "unit_price": 0, "total_price": 0}}
  ],
  "subtotal": 0,
  "discount": 0,
  "tax": 0,
  "total_amount": 0,
  "payment_method": "신용카드|체크카드|현금|간편결제 또는 null"
}}

{format_instructions}
"""


def _call_upstage_ocr(file_bytes: bytes, filename: str) -> str:
    """Upstage Document Digitization API로 텍스트 추출 (동기)"""
    api_key = os.getenv("UPSTAGE_API_KEY")
    if not api_key:
        raise ValueError("UPSTAGE_API_KEY 환경변수가 설정되지 않았습니다")

    response = requests.post(
        UPSTAGE_OCR_URL,
        headers={"Authorization": f"Bearer {api_key}"},
        files={"document": (filename, file_bytes)},
        data={"model": "ocr"},
        timeout=30,
    )

    if response.status_code != 200:
        raise RuntimeError(
            f"Upstage OCR API 오류 (HTTP {response.status_code}): {response.text[:300]}"
        )

    result = response.json()

    # 최상위 text 필드 우선, 없으면 pages 배열에서 조합
    text = result.get("text", "")
    if not text:
        pages = result.get("pages", [])
        text = "\n".join(p.get("text", "") for p in pages)

    return text.strip()


def _parse_to_expense_json(ocr_text: str) -> dict:
    """LangChain + ChatUpstage (Solar)로 OCR 텍스트 → 구조화 JSON (동기)"""
    api_key = os.getenv("UPSTAGE_API_KEY")

    llm = ChatUpstage(api_key=api_key, model="solar-pro", timeout=30)
    parser = JsonOutputParser()

    prompt = ChatPromptTemplate.from_messages([
        ("system", PARSE_SYSTEM),
        ("human", PARSE_HUMAN),
    ])

    chain = prompt | llm | parser

    return chain.invoke({
        "ocr_text": ocr_text,
        "format_instructions": parser.get_format_instructions(),
    })


def _safe_int(value, default: int = 0) -> int:
    try:
        return int(value or default)
    except (TypeError, ValueError):
        return default


async def parse_receipt(file_bytes: bytes, filename: str, save_path: str) -> dict:
    """영수증 전체 파싱 파이프라인 (비동기 진입점)

    1. Upstage OCR API → 텍스트 추출
    2. Solar LLM (LangChain) → 구조화 JSON
    3. 메타데이터 (id, created_at) 추가 후 반환
    """
    # 동기 I/O를 스레드풀에서 실행하여 이벤트 루프 블로킹 방지
    ocr_text = await asyncio.to_thread(_call_upstage_ocr, file_bytes, filename)

    if not ocr_text:
        raise ValueError("영수증에서 텍스트를 인식할 수 없습니다. 이미지를 확인해 주세요.")

    parsed = await asyncio.to_thread(_parse_to_expense_json, ocr_text)

    today = datetime.now(timezone.utc)

    return {
        "id": str(uuid.uuid4()),
        "created_at": today.isoformat(),
        "store_name": parsed.get("store_name") or "알 수 없음",
        "receipt_date": parsed.get("receipt_date") or today.strftime("%Y-%m-%d"),
        "receipt_time": parsed.get("receipt_time") or None,
        "category": parsed.get("category") or "기타",
        "items": [
            {
                "name": item.get("name", ""),
                "quantity": _safe_int(item.get("quantity"), 1),
                "unit_price": _safe_int(item.get("unit_price")),
                "total_price": _safe_int(item.get("total_price")),
            }
            for item in (parsed.get("items") or [])
        ],
        "subtotal": _safe_int(parsed.get("subtotal")),
        "discount": _safe_int(parsed.get("discount")),
        "tax": _safe_int(parsed.get("tax")),
        "total_amount": _safe_int(parsed.get("total_amount")),
        "payment_method": parsed.get("payment_method") or None,
        "raw_image_path": save_path,
    }
