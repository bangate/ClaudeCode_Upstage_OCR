#!/bin/bash
# 전체 의존성 설치 스크립트

PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"

echo "Installing backend dependencies..."
cd "$PROJECT_DIR"
python -m venv venv
source "venv/Scripts/activate" 2>/dev/null || source "venv/bin/activate" 2>/dev/null
cd backend && pip install -r requirements.txt

echo ""
echo "Installing frontend dependencies..."
cd "$PROJECT_DIR/frontend"
npm install

echo ""
echo "Done! Run './scripts/dev.sh' to start the dev servers."
