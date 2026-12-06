#!/usr/bin/env bash
# 本地预览：./serve.sh [端口]
set -e
PORT="${1:-8080}"
cd "$(dirname "$0")"
echo "印度牙高 VS → http://127.0.0.1:${PORT}"
exec python3 -m http.server "$PORT" --bind 0.0.0.0
