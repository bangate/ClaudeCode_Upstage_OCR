#!/bin/bash
# PRD 수락 기준 자동 업데이트 hook
# 트리거: Claude Code Stop 이벤트

PROJECT_DIR="C:/2026_바이브코딩/claude_ocr_1day"
PRD_FILE="${PROJECT_DIR}/PRD_영수증_지출관리앱.md"

claude -p "${PRD_FILE} 파일을 읽고, ${PROJECT_DIR} 디렉토리의 현재 파일 구조(backend/, frontend/ 등)를 확인하세요. 확인한 파일과 구현 내용을 바탕으로, PRD의 수락 기준 체크박스(- [ ]) 중 이미 구현 완료된 항목을 (- [x])로 업데이트하고 파일을 저장하세요. 이미 체크된 항목(- [x])은 변경하지 마세요. 실제로 존재하는 파일이나 코드를 근거로만 체크하세요." \
  --allowedTools Read,Write,Glob \
  2>/dev/null || true
