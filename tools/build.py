#!/usr/bin/env python3
"""Inject the shared <head> bits, header and footer into every page, and write sitemap.xml.

Each page keeps its own content; the shared parts live between marker comments:
    <!-- @head -->   ... <!-- /@head -->
    <!-- @header --> ... <!-- /@header -->
    <!-- @footer --> ... <!-- /@footer -->
Run after editing any page or APPS below:  python3 tools/build.py
"""
import datetime
import hashlib
import html as htmllib
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://www.funcra.app"

# Released apps, newest last. Add a new entry when an app goes live on the App Store
# (and create <slug>/index.html from an existing app page). Order = order in the footer.
APPS = [
    {"slug": "pitasho", "ja": "ピタ証", "en": "PitaSho"},
    {"slug": "wayleaf", "ja": "あしあとの栞", "en": "Wayleaf"},
    {"slug": "sepialeaf", "ja": "おもかげの栞", "en": "Sepialeaf"},
]

# Pages not linked from the site (apps not released yet) are still built but left out of the sitemap.
HIDDEN_DIRS = {"yorimichi", "shodoleaf", "myshobai", "suguremocon"}

# Japanese is the main language; English only when chosen with the switch or ?lang=en.
LANG_BOOT = (
    "<script>(function(){var d=document.documentElement,l;"
    "try{l=new URLSearchParams(location.search).get('lang')||localStorage.getItem('funcra-lang')}catch(e){}"
    "if(l!=='en'){l='ja'}"
    "d.setAttribute('data-lang',l);if(d.getAttribute('lang')==='ja'||d.getAttribute('lang')==='en'){d.setAttribute('lang',l)}d.classList.add('js')})();</script>"
)


# Inlined so that a stale cached stylesheet can never show both languages at once.
LANG_STYLE = (
    '<style>html[data-lang="ja"] [data-l="en"],html[data-lang="en"] [data-l="ja"]{display:none!important}</style>'
)


def version(name: str) -> str:
    """Short content hash, appended to CSS/JS URLs so browsers fetch the new file after a change."""
    return hashlib.sha1((ROOT / name).read_bytes()).hexdigest()[:8]


def head(p: str, noindex: bool, url: str, title: str, desc: str, image: str) -> str:
    robots = '\n    <meta name="robots" content="noindex">' if noindex else ""
    e = lambda v: htmllib.escape(v, quote=True)
    return f"""<!-- @head -->{robots}
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="format-detection" content="telephone=no">
    <meta name="theme-color" content="#ffffff">
    <link rel="icon" href="{p}favicon.ico" sizes="32x32">
    <link rel="icon" type="image/svg+xml" href="{p}favicon.svg">
    <link rel="icon" type="image/png" sizes="192x192" href="{p}icon-192.png">
    <link rel="apple-touch-icon" href="{p}apple-touch-icon.png">
    {LANG_BOOT}
    {LANG_STYLE}
    <link rel="stylesheet" href="{p}styles.css?v={version("styles.css")}">
    <link rel="canonical" href="{url}">
    <meta property="og:site_name" content="Funcra">
    <meta property="og:type" content="website">
    <meta property="og:locale" content="ja_JP">
    <meta property="og:locale:alternate" content="en_US">
    <meta property="og:url" content="{url}">
    <meta property="og:title" content="{e(title)}">
    <meta property="og:description" content="{e(desc)}">
    <meta property="og:image" content="{image}">
    <meta property="og:image:width" content="1200">
    <meta property="og:image:height" content="630">
    <meta name="twitter:card" content="summary_large_image">
    <!-- /@head -->"""


def t(ja: str, en: str) -> str:
    return f'<span data-l="ja">{ja}</span><span data-l="en">{en}</span>'


def header(p: str) -> str:
    return f"""<!-- @header -->
    <header class="header">
        <nav class="nav-container">
            <a class="brand" href="{p}index.html"><img src="{p}favicon.svg" alt=""><span>Funcra</span></a>
            <button class="hamburger" type="button" aria-label="Menu" aria-expanded="false"><span></span><span></span><span></span></button>
            <ul class="nav-menu">
                <li><a class="nav-link" href="{p}index.html#apps">{t("アプリ", "Apps")}</a></li>
                <li><a class="nav-link" href="{p}about.html">{t("私たちの想い", "Our story")}</a></li>
                <li><a class="nav-link" href="{p}contact.html">{t("お問い合わせ", "Contact")}</a></li>
                <li class="lang-item"><div class="lang-switch" role="group" aria-label="Language"><button type="button" data-set="ja">日本語</button><button type="button" data-set="en">EN</button></div></li>
            </ul>
        </nav>
    </header>
    <!-- /@header -->"""


def footer(p: str) -> str:
    apps = "\n".join(
        f'                        <li><a href="{p}{a["slug"]}/">{t(a["ja"], a["en"])}</a></li>' for a in APPS
    )
    return f"""<!-- @footer -->
    <footer class="footer">
        <div class="container">
            <div class="footer-grid">
                <div>
                    <a class="brand" href="{p}index.html"><img src="{p}favicon.svg" alt=""><span>Funcra</span></a>
                    <p>{t("日本でiPhone・iPadのアプリをつくっています。", "We make iPhone and iPad apps in Japan.")}</p>
                </div>
                <div>
                    <h4>{t("アプリ", "Apps")}</h4>
                    <ul>
{apps}
                    </ul>
                </div>
                <div>
                    <h4>Funcra</h4>
                    <ul>
                        <li><a href="{p}about.html">{t("私たちの想い", "Our story")}</a></li>
                        <li><a href="{p}contact.html">{t("お問い合わせ", "Contact")}</a></li>
                        <li><a href="{p}privacy.html">{t("プライバシーポリシー", "Privacy Policy")}</a></li>
                        <li><a href="{p}terms.html">{t("利用規約", "Terms of Service")}</a></li>
                    </ul>
                </div>
            </div>
            <p class="footer-bottom">&copy; 2025–<span data-year>2026</span> Funcra Tech</p>
        </div>
    </footer>
    <!-- /@footer -->"""


def migrate(html: str) -> str:
    """One-time conversion of an old page: wrap old header/footer/head bits in markers."""
    if "<!-- @header -->" not in html:
        html = re.sub(r"<header class=\"header\">.*?</header>", "<!-- @header --><!-- /@header -->", html, flags=re.S)
    if "<!-- @footer -->" not in html:
        html = re.sub(r"<footer class=\"footer\">.*?</footer>", "<!-- @footer --><!-- /@footer -->", html, flags=re.S)
    if "<!-- @head -->" not in html:
        # Drop the old shared head lines (noindex robots tags, fonts, icons, css) and insert the marker.
        drop = re.compile(
            r"\s*<(meta (charset|name=\"(viewport|robots|googlebot|bingbot|referrer|format-detection)\")"
            r"|meta http-equiv=\"X-Robots-Tag\"|link rel=\"(icon|apple-touch-icon|stylesheet)\""
            r"|link href=\"https://fonts\.googleapis\.com)[^>]*>"
        )
        html = drop.sub("", html)
        html = html.replace("<head>", "<head>\n    <!-- @head --><!-- /@head -->", 1)
    return html


def replace_block(html: str, name: str, block: str) -> str:
    pat = re.compile(rf"<!-- @{name} -->.*?<!-- /@{name} -->", re.S)
    if not pat.search(html):
        raise SystemExit(f"missing @{name} marker")
    return pat.sub(lambda _: block, html, count=1)


# Page-level tags that the shared head now writes; removed from pages so they are not duplicated.
GENERATED_TAGS = re.compile(r'\n[ \t]*<(link rel="canonical"|meta property="og:|meta name="twitter:)[^>]*>')


def page_url(rel: Path) -> str:
    return SITE + "/" + str(rel).replace("index.html", "")


def last_modified(page: Path) -> str:
    """Date of the last commit that touched the page; today if it has uncommitted changes."""
    today = datetime.date.today().isoformat()
    dirty = subprocess.run(["git", "status", "--porcelain", "--", str(page)], cwd=ROOT,
                           capture_output=True, text=True).stdout.strip()
    if dirty:
        return today
    out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", str(page)], cwd=ROOT,
                         capture_output=True, text=True).stdout.strip()
    return out or today


def main() -> None:
    pages = sorted(p for p in ROOT.rglob("*.html") if ".git" not in p.parts and "tools" not in p.parts)
    urls = []
    for page in pages:
        rel = page.relative_to(ROOT)
        prefix = "../" * (len(rel.parts) - 1)
        html = migrate(page.read_text(encoding="utf-8"))
        hidden = rel.parts[0] in HIDDEN_DIRS
        title = re.search(r"<title>(.*?)</title>", html, re.S).group(1).strip()
        found = re.search(r'<meta name="description" content="([^"]*)"', html)
        if not found:
            raise SystemExit(f"{rel}: missing meta description")
        desc = htmllib.unescape(found.group(1))
        app_og = ROOT / "assets" / "apps" / rel.parts[0] / "og.png"
        image = f"{SITE}/assets/apps/{rel.parts[0]}/og.png" if len(rel.parts) > 1 and app_og.exists() else f"{SITE}/assets/og.png"
        html = GENERATED_TAGS.sub("", html)
        html = replace_block(html, "head", head(prefix, hidden, page_url(rel), htmllib.unescape(title), desc, image))
        html = replace_block(html, "header", header(prefix))
        html = replace_block(html, "footer", footer(prefix))
        html = re.sub(r'<script src="((?:\.\./)*)script\.js[^"]*"></script>',
                      lambda m: f'<script src="{m.group(1)}script.js?v={version("script.js")}"></script>', html)
        if html != page.read_text(encoding="utf-8"):
            page.write_text(html, encoding="utf-8")
        if not hidden:
            urls.append((page_url(rel), last_modified(page)))
    sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sitemap += [f"  <url><loc>{u}</loc><lastmod>{d}</lastmod></url>" for u, d in urls]
    sitemap.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(sitemap) + "\n", encoding="utf-8")
    print(f"built {len(pages)} pages, {len(urls)} in sitemap")


if __name__ == "__main__":
    main()
