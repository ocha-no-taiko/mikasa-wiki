# mikasa-wiki

架空の記事「三暈核融合施設事故」を、手元の MediaWiki で Wikipedia 風に表示するための設定と記事データ。
公開版は架空の百科事典「ヒカゲペディア（Hikagepedia）」として https://sun-incident-wiki.ocha-no-taiko.com/ に置く（`docs/` を GitHub Pages が配信し、DNS は Cloudflare）。
MediaWiki 本体はこのリポジトリに含めず、`config.json` の `mediawiki_dir` で指す。

## 必要なもの

- MediaWiki 1.46（展開したフォルダ）
- PHP 8.3 以上（`brew install php@8.4`）、`jq`、`sqlite3`

## 使い方

```bash
./scripts/setup.sh   # 初回：SQLite でインストールし、追加設定をつなぎ、記事を取り込む（何度実行してもよい）
./scripts/serve.sh   # http://localhost:8091/ で開く
./scripts/import.sh  # 記事やテンプレートを書き換えたあとに反映する
./scripts/export.sh  # 公開用の静的ページを docs/ に書き出す（wiki が止まっていれば一時的に起動する）
```

### 公開の手順

1. 記事を直したら `./scripts/import.sh` → `./scripts/export.sh`
2. `docs/` ごとコミットして main に push すると、GitHub Pages が配信し直す

`docs/` は記事1本と CSS・アイコンだけの静的ページ。JavaScript は外し、書き出していないページ（赤リンク・履歴・ログインなど）へのリンクはクリックできないようにしている。
`config.json` の `public.noindex` が true のあいだは、検索エンジンに載せない（`<meta name="robots">`）。`docs/CNAME`（独自ドメイン）と `.nojekyll` も書き出しのたびに作り直す。

管理者のパスワードは `data/admin-password.txt`（Git には入れない）。

## ファイル

| 場所 | 中身 |
|---|---|
| `config.json` | MediaWiki・PHP の場所、ポート、サイト名、ロゴの文字、スキン、拡張機能、画面の文言（`messages`） |
| `pages/main/*.wiki` | 記事。ファイル名がそのまま記事名になる |
| `pages/template/*.wiki` | `Template:` のページ（`Infobox 事故`、`Main`） |
| `pages/mediawiki/*` | `MediaWiki:` のページ（`Common.css` に情報ボックスなどの見た目） |
| `LocalSettings.custom.php` | `config.json` を読む追加設定。MediaWiki の `LocalSettings.php` の末尾から読み込まれる |
| `router.php` | `php -S` 用。`/wiki/記事名` の URL と、トップから記事への転送 |
| `scripts/export.py` | 公開用の書き出し（`export.sh` から呼ばれる） |
| `docs/` | 書き出した公開用ページ（GitHub Pages の配信元。手で編集しない） |
| `tasks/` | 手作業やほかのエージェントに渡す手順書（`cloudflare-dns-for-chrome.md` は Claude in Chrome 向けの DNS 設定） |

## 書き方の決まり

- 記事の冒頭には `{{架空}}`（フィクションの注意書き）を置く
- 実在の項目（核融合炉、茨城県など）は日本語版ウィキペディアへのリンク `[[jawp:記事名|表示]]`
- 架空の項目（三暈町、たいよう団地など）は wiki 内のリンク `[[三暈町]]`。記事がなければ赤いリンクになる
