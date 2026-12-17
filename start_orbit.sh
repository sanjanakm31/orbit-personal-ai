#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

if ! command -v python3 >/dev/null 2>&1; then
  echo "Python 3.12 is required. Install it from https://www.python.org/downloads/ and retry."
  exit 1
fi

if [ ! -d .venv ]; then
  python3 -m venv .venv
fi
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

if [ ! -f .env ]; then
  cp .env.example .env
  SECRET="$(python -c 'import secrets; print(secrets.token_hex(32))')"
  python - "$SECRET" <<'PY'
from pathlib import Path
import sys
p = Path('.env')
s = p.read_text()
s = s.replace('SECRET_KEY=generate-a-unique-random-secret-at-least-32-characters', f'SECRET_KEY={sys.argv[1]}')
p.write_text(s)
PY
fi

echo "ORBIT is starting at http://127.0.0.1:8000"
exec uvicorn app.main:app --host 127.0.0.1 --port 8000
