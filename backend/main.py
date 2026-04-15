import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers import upload, expenses, summary

load_dotenv()

app = FastAPI(
    title="Receipt Expense Tracker API",
    description="영수증 OCR 기반 지출 관리 API",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload.router, prefix="/api", tags=["upload"])
app.include_router(expenses.router, prefix="/api", tags=["expenses"])
app.include_router(summary.router, prefix="/api", tags=["summary"])

# uploads/ 디렉토리 자동 생성
Path("uploads").mkdir(exist_ok=True)


@app.get("/")
async def root():
    return {"status": "ok", "message": "Receipt Expense Tracker API"}
