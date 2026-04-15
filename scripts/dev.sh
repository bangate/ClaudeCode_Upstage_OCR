#!/bin/bash
# 개발 서버 실행 스크립트
# Backend (FastAPI) + Frontend (Vite) 동시 실행

PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"

echo "Starting backend (FastAPI)..."
cd "$PROJECT_DIR/backend"
source "../venv/Scripts/activate" 2>/dev/null || source "../venv/bin/activate" 2>/dev/null
uvicorn main:app --reload --port 8000 &
BACKEND_PID=$!

echo "Starting frontend (Vite)..."
cd "$PROJECT_DIR/frontend"
npm run dev &
FRONTEND_PID=$!

echo ""
echo "  Backend:  http://localhost:8000"
echo "  Frontend: http://localhost:5173"
echo "  API Docs: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop all servers."

trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit" INT TERM
wait
