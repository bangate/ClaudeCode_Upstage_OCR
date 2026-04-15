# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 프로젝트 개요

AI 기반 영수증 지출 관리 앱 (1일 스프린트). Upstage Vision LLM으로 영수증 이미지를 OCR 파싱하여 지출을 구조화된 JSON으로 저장하고 대시보드로 조회하는 풀스택 웹앱.

## 기술 스택

- **Frontend**: React 18 + Vite 5 + TailwindCSS 3 + Axios
- **Backend**: Python FastAPI 0.111+ + LangChain 0.2+
- **OCR**: Upstage Vision LLM (`document-digitization-vision`) — API Key는 `UPSTAGE_API_KEY` 환경변수
- **이미지 처리**: Pillow, pdf2image
- **데이터 저장**: `backend/data/expenses.json` (DB 없음, JSON 파일)
- **배포**: Vercel (serverless) — `vercel.json`으로 프론트/백 라우팅

## 개발 명령어

### Backend

```bash
# 의존성 설치
cd backend && pip install -r requirements.txt

# 개발 서버 실행 (http://localhost:8000)
uvicorn main:app --reload

# API 문서 확인
open http://localhost:8000/docs
```

### Frontend

```bash
# 의존성 설치
cd frontend && npm install

# 개발 서버 실행 (http://localhost:5173)
npm run dev

# 프로덕션 빌드
npm run build
```

### 환경변수 설정

```bash
# backend/.env (또는 Vercel 환경변수)
UPSTAGE_API_KEY=<Upstage API Key>
```

## 디렉토리 구조 (구현 목표)

```
backend/
├── main.py                  # FastAPI 앱 진입점, CORS 설정
├── requirements.txt
├── routers/
│   ├── upload.py            # POST /api/upload — OCR 파싱
│   └── expenses.py          # GET/PUT/DELETE /api/expenses
├── services/
│   └── ocr_parser.py        # LangChain + Upstage 연동, JSON 추출 로직
└── data/
    └── expenses.json        # 지출 데이터 영속 저장

frontend/
├── index.html
├── vite.config.js           # /api/* → localhost:8000 프록시
├── src/
│   ├── pages/
│   │   ├── Dashboard.jsx    # 지출 목록 + 요약 통계
│   │   └── UploadPage.jsx   # 영수증 업로드 + OCR 미리보기
│   ├── components/
│   │   ├── DropZone.jsx     # 드래그앤드롭 업로드
│   │   ├── ExpenseCard.jsx  # 개별 지출 카드
│   │   └── SummaryCard.jsx  # 통계 요약
│   └── api/
│       └── axiosInstance.js # Axios 기본 설정

vercel.json                  # 프론트/백 라우팅 설정
images/                      # OCR 테스트용 영수증 샘플 11장 (한국어)
```

## API 설계

| Method | Endpoint | 설명 |
|--------|----------|------|
| POST | `/api/upload` | 영수증 이미지/PDF 업로드 → OCR 파싱 → JSON 반환 |
| GET | `/api/expenses` | 지출 목록 조회 (`?from=DATE&to=DATE`) |
| DELETE | `/api/expenses/{id}` | 지출 삭제 |
| PUT | `/api/expenses/{id}` | 지출 수정 |
| GET | `/api/summary` | 통계 조회 (`?month=YYYY-MM`) |

## 지출 데이터 스키마

```json
{
  "id": "uuid-v4",
  "created_at": "ISO8601",
  "store_name": "이마트 강남점",
  "receipt_date": "YYYY-MM-DD",
  "receipt_time": "HH:MM",
  "category": "식료품",
  "items": [{ "name": "", "quantity": 1, "unit_price": 0, "total_price": 0 }],
  "subtotal": 0,
  "discount": 0,
  "tax": 0,
  "total_amount": 0,
  "payment_method": "신용카드",
  "raw_image_path": "uploads/..."
}
```

## 핵심 제약사항

- **Vercel 파일시스템**: Serverless 환경에서는 요청 간 파일시스템이 유지되지 않음. 로컬 개발 시 JSON 파일 저장 가능하나, 배포 시 Vercel KV(Redis) 또는 Railway/Render로 백엔드 이전 필요.
- **파일 업로드 제한**: 최대 10MB, JPG/PNG/PDF만 허용. 서버에서 반드시 검증.
- **OCR 응답 시간**: 목표 10초 이내. LangChain 타임아웃 설정 필수.
- **1차 범위 외**: 사용자 인증, DB, 다국어, 모바일 네이티브 앱은 MVP 범위 아님.

## 참고 문서

- `PRD_영수증_지출관리앱.md` — 상세 제품 요구사항 (v1.2)
- `프로그램개요서_영수증_지출관리앱.md` — 고수준 아키텍처 및 개발 단계
- `images/` — OCR 테스트용 한국어 영수증 샘플 이미지
