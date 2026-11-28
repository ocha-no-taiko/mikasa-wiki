#!/bin/bash
# pages/ と config.json の messages を wiki に書き込む。内容が同じページは変更なしで飛ばされる。
#   pages/main/記事名.wiki      → 記事名
#   pages/template/名前.wiki    → Template:名前
#   pages/mediawiki/名前.*      → MediaWiki:名前（拡張子が .css / .js ならそのまま付ける）
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CONF="$ROOT/config.json"
MW="$(jq -r .mediawiki_dir "$CONF")"
PHP="$(jq -r .php "$CONF")"
USER_NAME="$(jq -r .admin_user "$CONF")"
SUMMARY="$(jq -r .edit_summary "$CONF")"

edit() { # タイトル  ←標準入力
	"$PHP" "$MW/maintenance/run.php" edit --user "$USER_NAME" --summary "$SUMMARY" -- "$1" | sed "s|^|  [$1] |"
}

shopt -s nullglob
for f in "$ROOT"/pages/main/*.wiki; do
	n="$(basename "$f" .wiki)"; edit "$n" < "$f"
done
for f in "$ROOT"/pages/template/*.wiki; do
	n="$(basename "$f" .wiki)"; edit "Template:$n" < "$f"
done
for f in "$ROOT"/pages/mediawiki/*; do
	n="$(basename "$f")"; n="${n%.wiki}"; edit "MediaWiki:$n" < "$f"
done
# メインページ（ロゴの行き先）は site.main_page への転送にする
echo "#REDIRECT [[$(jq -r .site.main_page "$CONF")]]" | edit "メインページ"

for k in $(jq -r '.messages | keys[]' "$CONF"); do
	jq -r --arg k "$k" '.messages[$k]' "$CONF" | edit "MediaWiki:$k"
done

# メッセージの変更をすぐ反映させる
"$PHP" "$MW/maintenance/run.php" rebuildmessages >/dev/null
