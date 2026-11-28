#!/bin/bash
# MediaWiki を SQLite で入れ、追加設定をつなぎ、ロゴを作って記事を取り込む。何度実行してもよい。
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CONF="$ROOT/config.json"
MW="$(jq -r .mediawiki_dir "$CONF")"
PHP="$(jq -r .php "$CONF")"
PORT="$(jq -r .port "$CONF")"

mkdir -p "$ROOT/data" "$ROOT/assets"

if [ ! -f "$MW/LocalSettings.php" ]; then
	PASSFILE="$ROOT/data/admin-password.txt"
	if [ ! -f "$PASSFILE" ]; then
		( umask 077; LC_ALL=C tr -dc 'A-Za-z0-9' </dev/urandom | head -c 24 > "$PASSFILE" )
	fi
	"$PHP" "$MW/maintenance/run.php" install \
		--dbtype=sqlite --dbpath="$ROOT/data" --dbname=mikasa_wiki \
		--lang="$(jq -r .site.language "$CONF")" \
		--server="http://localhost:$PORT" --scriptpath="" \
		--skins=Vector \
		--extensions="$(jq -r '.extensions | join(",")' "$CONF")" \
		--passfile="$PASSFILE" \
		"$(jq -r .site.name "$CONF")" "$(jq -r .admin_user "$CONF")"
fi

# 追加設定（config.json を読む）を LocalSettings.php の末尾につなぐ
LINE="require_once '$ROOT/LocalSettings.custom.php';"
grep -qF "$LINE" "$MW/LocalSettings.php" || printf '\n%s\n' "$LINE" >> "$MW/LocalSettings.php"

# ロゴ（文字だけの SVG）
WORD="$(jq -r .site.logo_wordmark "$CONF")"
TAG="$(jq -r .site.logo_tagline "$CONF")"
cat > "$ROOT/assets/wordmark.svg" <<SVG
<svg xmlns="http://www.w3.org/2000/svg" width="120" height="30" viewBox="0 0 120 30">
  <text x="60" y="17" text-anchor="middle" font-family="Hiragino Mincho ProN, serif" font-size="16" fill="#000">$WORD</text>
  <text x="60" y="28" text-anchor="middle" font-family="Hiragino Mincho ProN, serif" font-size="8" fill="#000">$TAG</text>
</svg>
SVG

"$PHP" "$MW/maintenance/run.php" update --quick --skip-external-dependencies >/dev/null

# 実在の項目は日本語版ウィキペディアへ（[[jawp:記事名]]）
DB="$ROOT/data/mikasa_wiki.sqlite"
sqlite3 "$DB" "INSERT OR REPLACE INTO interwiki (iw_prefix, iw_url, iw_api, iw_wikiid, iw_local, iw_trans) VALUES ('jawp', 'https://ja.wikipedia.org/wiki/\$1', '', '', 0, 0);"

"$ROOT/scripts/import.sh"
echo "セットアップ完了: scripts/serve.sh で http://localhost:$PORT/"
