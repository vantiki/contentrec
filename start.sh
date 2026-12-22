#!/usr/bin/env bash
set -Eeuo pipefail
trap 'echo "Ошибка запуска на строке $LINENO. Проверьте сообщение выше." >&2' ERR
cd -- "$(dirname -- "$0")"
command -v python3 >/dev/null || { echo 'Установите Python 3 (3.10 или новее)'; exit 1; }
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)' || { echo 'Нужен Python 3.10 или новее'; exit 1; }
if [ ! -x .venv/bin/python ]; then python3 -m venv .venv || { echo 'Установите python3-venv и повторите запуск'; exit 1; }; fi
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python manage.py migrate
.venv/bin/python manage.py seed_demo
.venv/bin/python manage.py setup_admin
.venv/bin/python manage.py check
exec .venv/bin/python manage.py runserver "127.0.0.1:${PORT:-8000}"
