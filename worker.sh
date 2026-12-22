#!/usr/bin/env bash
set -e
cd -- "$(dirname -- "$0")"
exec .venv/bin/python manage.py refresh_feed --interval "${INTERVAL:-900}" "$@"
