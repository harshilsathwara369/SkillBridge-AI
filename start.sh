#!/usr/bin/env bash
# macOS / Linux: ./start.sh
cd "$(dirname "$0")/backend"
[ -d .venv ] || python3 -m venv .venv
. .venv/bin/activate && pip install -q -r requirements.txt
[ -f .env ] || cp .env.example .env
uvicorn main:app --host 127.0.0.1 --port 8000 &
cd ../frontend && [ -d node_modules ] || npm install
npm run dev
