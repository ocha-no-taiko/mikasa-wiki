#!/bin/bash
# 公開用の静的ページを config.json の public.out_dir（dist/）に書き出す。
# wiki が起動していなければ、書き出しのあいだだけ起動する。
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PORT="$(jq -r .port "$ROOT/config.json")"
SERVER_PID=""
if ! curl -s -o /dev/null "http://localhost:$PORT/"; then
	"$ROOT/scripts/serve.sh" >/dev/null 2>&1 &
	SERVER_PID=$!
	trap 'kill $SERVER_PID 2>/dev/null' EXIT
	for _ in $(seq 50); do curl -s -o /dev/null "http://localhost:$PORT/" && break; sleep 0.2; done
fi
python3 -I "$ROOT/scripts/export.py"
