"""expenses.json 파일 기반 CRUD 스토어

모든 쓰기 작업은 threading.Lock으로 동시성 보호.
"""

import json
import threading
from pathlib import Path
from typing import Optional

DATA_FILE = Path(__file__).parent.parent / "data" / "expenses.json"
_lock = threading.Lock()


def _load() -> list:
    """파일에서 지출 목록 읽기 (락 없음 — 호출자가 관리)"""
    if not DATA_FILE.exists():
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def _save(expenses: list) -> None:
    """지출 목록 파일에 쓰기 (락 없음 — 호출자가 관리)"""
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(expenses, f, ensure_ascii=False, indent=2)


# ── 공개 API ──────────────────────────────────────────────────────────────────

def load_expenses() -> list:
    """전체 지출 목록 반환"""
    with _lock:
        return _load()


def add_expense(expense: dict) -> dict:
    """지출 항목 추가 후 저장"""
    with _lock:
        data = _load()
        data.append(expense)
        _save(data)
    return expense


def get_expense(expense_id: str) -> Optional[dict]:
    """ID로 지출 항목 조회, 없으면 None"""
    with _lock:
        data = _load()
    return next((e for e in data if e.get("id") == expense_id), None)


def update_expense(expense_id: str, updates: dict) -> Optional[dict]:
    """ID로 지출 항목 부분 수정. 성공 시 수정된 항목 반환, 없으면 None.

    id, created_at, raw_image_path 는 수정 불가.
    """
    _immutable = {"id", "created_at", "raw_image_path"}

    with _lock:
        data = _load()
        for i, expense in enumerate(data):
            if expense.get("id") == expense_id:
                for key, value in updates.items():
                    if key not in _immutable and value is not None:
                        data[i][key] = value
                _save(data)
                return data[i]
    return None


def delete_expense(expense_id: str) -> bool:
    """ID로 지출 항목 삭제. 성공 시 True, 없으면 False."""
    with _lock:
        data = _load()
        filtered = [e for e in data if e.get("id") != expense_id]
        if len(filtered) == len(data):
            return False
        _save(filtered)
    return True
