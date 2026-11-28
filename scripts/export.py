"""手元の wiki（scripts/serve.sh で起動中）から、公開用の静的ページを書き出す。

- config.json の site.main_page の記事を <out_dir>/index.html にする
- CSS（load.php）と、その中の画像を <out_dir>/assets/ に保存してリンクを書き換える
- JavaScript は外す（Vector 2022 は JS なしでも同じ見た目で表示できる）
- 書き出さないページへのリンク（赤リンク・履歴・ログインなど）は、見た目を残してクリックできないようにする
- GitHub Pages 用に CNAME（public.domain）と .nojekyll を置く
- 検索エンジンに載せない指定は MediaWiki の <meta name="robots">（public.noindex）
"""
import hashlib
import json
import re
import shutil
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONF = json.loads((ROOT / "config.json").read_text())
BASE = f"http://localhost:{CONF['port']}"
OUT = ROOT / CONF["public"]["out_dir"]
MAIN = CONF["site"]["main_page"]
DOMAIN = CONF["public"]["domain"]


TYPES = {"image/svg+xml": ".svg", "image/png": ".png", "image/gif": ".gif", "image/jpeg": ".jpg",
         "image/webp": ".webp", "font/woff2": ".woff2", "font/woff": ".woff", "text/css": ".css"}


def fetch(path: str) -> bytes:
    return fetch_typed(path)[0]


def fetch_typed(path: str) -> tuple[bytes, str]:
    """中身と、Content-Type から決めた拡張子を返す（load.php の画像は .php にしない）。"""
    with urllib.request.urlopen(urllib.parse.urljoin(BASE, path), timeout=60) as r:
        ctype = r.headers.get_content_type()
        return r.read(), TYPES.get(ctype, Path(urllib.parse.urlparse(path).path).suffix or ".bin")


def save_asset(url: str) -> str:
    data, ext = fetch_typed(url)
    name = asset_name(url, ext)
    (OUT / "assets" / name).write_bytes(data)
    return name


def asset_name(url: str, ext: str) -> str:
    return hashlib.sha1(url.encode()).hexdigest()[:12] + ext


def save_css(href: str) -> str:
    """CSS を保存し、中の url(...) の画像も保存して書き換える。保存先の公開パスを返す。"""
    css = fetch(href).decode("utf-8")

    def repl(m):
        raw = m.group(2)
        if raw.startswith(("data:", "#")):
            return m.group(0)
        url = urllib.parse.urljoin(urllib.parse.urljoin(BASE, href), raw)
        name = save_asset(url)
        return f"url({m.group(1)}/assets/{name}{m.group(1)})"

    css = re.sub(r"""url\((['"]?)([^'")]+)\1\)""", repl, css)
    name = asset_name(href, ".css")
    (OUT / "assets" / name).write_text(css, encoding="utf-8")
    return f"/assets/{name}"


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "assets").mkdir(parents=True)

    main_path = "/wiki/" + urllib.parse.quote(MAIN.replace(" ", "_"))
    html = fetch(main_path).decode("utf-8")

    # JavaScript を外す（html の class は client-nojs のまま残る）
    html = re.sub(r"<script\b[^>]*>.*?</script>", "", html, flags=re.S)

    # CSS は保存して差し替え、それ以外の <link>（編集・RSS・検索など）は外す
    def link(m):
        tag = m.group(0)
        if 'rel="stylesheet"' in tag:
            href = re.search(r'href="([^"]+)"', tag).group(1).replace("&amp;", "&")
            return f'<link rel="stylesheet" href="{save_css(href)}"/>'
        if 'rel="canonical"' in tag:
            return f'<link rel="canonical" href="https://{DOMAIN}/"/>'
        return ""

    html = re.sub(r"<link\b[^>]*>", link, html)

    # ロゴ（setup.sh が作る SVG）
    shutil.copy(ROOT / "assets" / "wordmark.svg", OUT / "assets" / "wordmark.svg")
    html = html.replace('src="/mikasa-assets/wordmark.svg"', 'src="/assets/wordmark.svg"')

    # この記事とメインページへのリンクはトップへ。ほかの内部リンクはクリックできなくする
    keep = {MAIN.replace(" ", "_"), "メインページ"}

    def href(m):
        value = m.group(1).replace("&amp;", "&")
        if not value.startswith("/"):
            return m.group(0)  # 外部リンク・ページ内の # はそのまま
        path, _, frag = value.partition("#")
        if path.startswith("/wiki/") and urllib.parse.unquote(path[len("/wiki/"):]) in keep:
            return f'href="/{"#" + frag if frag else ""}"'
        if path.startswith("/assets/"):
            return m.group(0)
        return 'aria-disabled="true"'

    html = re.sub(r'href="([^"]*)"', href, html)

    # 画像（「Powered by MediaWiki」など）も保存する
    def src(m):
        value = m.group(1).replace("&amp;", "&")
        if not value.startswith("/") or value.startswith("/assets/"):
            return m.group(0)
        name = save_asset(value)
        return f'src="/assets/{name}"'

    html = re.sub(r'src="([^"]*)"', src, html)
    html = re.sub(r'\s+srcset="[^"]*"', "", html)

    # 検索欄は飾りにする
    html = re.sub(r'<form\b[^>]*action="[^"]*"', lambda m: re.sub(r' action="[^"]*"', "", m.group(0)), html)
    html = re.sub(r'(<input\b[^>]*name="search"[^>]*?)(/?>)', r"\1 disabled\2", html)

    # クリックできないリンクの見た目（カーソルだけ変える）
    html = html.replace(
        "</head>",
        "<style>a[aria-disabled=\"true\"]{cursor:default}</style></head>",
    )

    (OUT / "index.html").write_text(html, encoding="utf-8")

    # GitHub Pages: 独自ドメインと、Jekyll を通さない指定（書き出しのたびに消えないようここで作る）
    (OUT / "CNAME").write_text(DOMAIN + "\n")
    (OUT / ".nojekyll").write_text("")

    leftover = sorted(set(re.findall(r'(?:href|src)="(/(?!assets/|#|")[^"]*)"', html)))
    print(f"書き出し: {OUT}（{sum(1 for _ in OUT.rglob('*') if _.is_file())} ファイル）")
    if leftover:
        print("残った内部リンク:", leftover, file=sys.stderr)


if __name__ == "__main__":
    main()
