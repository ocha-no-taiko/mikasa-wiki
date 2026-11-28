#!/bin/bash
# wiki を http://localhost:<port>/ で開く（止めるときは Ctrl+C）
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CONF="$ROOT/config.json"
PHP_CLI_SERVER_WORKERS=4 exec "$(jq -r .php "$CONF")" -S "localhost:$(jq -r .port "$CONF")" -t "$(jq -r .mediawiki_dir "$CONF")" "$ROOT/router.php"
