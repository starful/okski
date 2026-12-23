"""OKSki. oktemplate과 같은 구조: 지도 첫 화면, /ski/<id>_<lang> 상세, /guide 목록, /guide/<id>_<lang>.

언어: 글은 파일 이름 끝의 언어를 따른다. 첫 화면, /guide, /about, /privacy는 ?lang=en, ?lang=ja이고 없으면 한국어다.
"""
import json
import os
import re
from pathlib import Path

import frontmatter
import markdown
from flask import Flask, Response, abort, jsonify, redirect, render_template, request
from flask_compress import Compress

from .config import SITE_CONFIG
from .i18n import LOCALES, T

ROOT = Path(__file__).parent
CONTENT_DIR = ROOT / "content"
GUIDE_DIR = CONTENT_DIR / "guides"
LIVE = os.getenv("OKSKI_LIVE") == "1"
MAPS_KEY = os.getenv("GOOGLE_MAPS_API_KEY", "").strip()

app = Flask(__name__)
Compress(app)

LANGS = tuple(T)
DEFAULT_LANG = SITE_CONFIG["default_lang"]
DOC_ID = re.compile(rf"([a-z0-9_]+)_({'|'.join(LANGS)})")

CACHED_DATA = json.loads((ROOT / "static/json/items_data.json").read_text(encoding="utf-8"))
RESORTS = CACHED_DATA[SITE_CONFIG["data_key"]]


def load_guides():
    guides = [{**frontmatter.load(p).metadata, "id": p.stem} for p in GUIDE_DIR.glob("*.md")]
    return sorted(guides, key=lambda g: g.get("order", 99))


GUIDES = load_guides()
PLACES = {r["id"]: r for r in RESORTS}


def guide_photo(meta):
    """가이드 표지는 글에서 다루는 스키장의 구글 사진을 쓴다."""
    r = PLACES[meta["photo_resort"]]
    return {"place_id": r["place_id"], "name": r["title"].split(":")[0], "n": meta.get("photo_n", 0)}


for g in GUIDES:
    g["photo"] = guide_photo(g)


def render_md(folder, doc_id):
    if not DOC_ID.fullmatch(doc_id):
        abort(404)
    path = folder / f"{doc_id}.md"
    if not path.exists():
        abort(404)
    post = frontmatter.load(path)
    html = markdown.markdown(post.content, extensions=["tables", "sane_lists"])
    html = html.replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>")
    html = re.sub(r"\d[\d,]*円", r'<span class="price">\g<0></span>', html)  # 일본어는 숫자와 円 사이에서도 줄이 바뀐다
    return {**post.metadata, "id": doc_id}, html


def current_lang():
    doc = DOC_ID.fullmatch((request.view_args or {}).get("doc_id", ""))
    lang = doc[2] if doc else request.args.get("lang")
    return lang if lang in LANGS else DEFAULT_LANG


def in_lang(docs, lang):
    return [d for d in docs if d["lang"] == lang]


def page_url(path, lang):
    """글이 아닌 화면의 주소. 기본 언어는 ?lang을 붙이지 않는다."""
    return path if lang == DEFAULT_LANG else f"{path}?lang={lang}"


def page_alternates(path):
    return {lang: page_url(path, lang) for lang in LANGS}


def doc_alternates(prefix, docs, doc_id):
    """같은 글의 언어별 주소. 아직 없는 언어는 빠진다."""
    base = DOC_ID.fullmatch(doc_id)[1]
    ids = {d["id"] for d in docs}
    return {lang: f"{prefix}/{base}_{lang}" for lang in LANGS if f"{base}_{lang}" in ids}


def filter_buttons(lang):
    shown = [c for c in SITE_CONFIG["categories"] if c.get("filter", True)]
    return [{"theme": "all", "label": SITE_CONFIG["all_label"][lang]}] + [
        {"theme": c[lang], "label": f"{c['emoji']} {c[lang]}"} for c in shown]


def family_sites(lang):
    rows = []
    for s in SITE_CONFIG["family_sites"]:
        use = lang if lang in s["langs"] else "en"
        rows.append({**s, "desc": s["desc"][lang], "url": s["url"] + ("" if use == "en" else f"?lang={use}")})
    return rows


@app.context_processor
def shared():
    lang = current_lang()
    return {"site": SITE_CONFIG, "live": LIVE, "total_items": len(in_lang(RESORTS, lang)), "last_updated": CACHED_DATA["last_updated"],
            "lang": lang, "t": T[lang], "langs": LANGS, "locales": LOCALES, "url": lambda p: page_url(p, lang),
            "family_sites": family_sites(lang), "maps_key": MAPS_KEY}


@app.before_request
def one_url_per_page():
    """기본 언어를 ?lang으로 부르면 짧은 주소로 보낸다."""
    if request.path in ("/", "/guide", "/about", "/privacy") and request.args.get("lang") == DEFAULT_LANG:
        rest = "&".join(p for p in request.query_string.decode().split("&") if p != f"lang={DEFAULT_LANG}")
        return redirect(request.path + (f"?{rest}" if rest else ""), 301)


@app.after_request
def headers(resp):
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    if not LIVE:
        resp.headers["X-Robots-Tag"] = "noindex"
    return resp


def page(template, path, **kw):
    """글이 아닌 화면. path는 대표 주소, alternates는 언어별 주소."""
    return render_template(template, path=page_url(path, current_lang()), alternates=page_alternates(path), **kw)


@app.get("/")
def index():
    lang = current_lang()
    resorts = in_lang(RESORTS, lang)
    buttons = filter_buttons(lang)
    for b in buttons:
        b["count"] = sum(b["theme"] in ("all", *r["categories"]) for r in resorts)
    return page("index.html", "/", guides=in_lang(GUIDES, lang)[:3], resorts=resorts, buttons=buttons)


@app.get("/api/resorts")
def api_resorts():
    return jsonify({**CACHED_DATA, "resorts": in_lang(RESORTS, current_lang())})


@app.get("/ski/<doc_id>")
def item_detail(doc_id):
    post, content = render_md(CONTENT_DIR, doc_id)
    lang = current_lang()
    others = [r for r in in_lang(RESORTS, lang) if r["id"] != doc_id][:3]
    return render_template("detail.html", path=f"/ski/{doc_id}", alternates=doc_alternates("/ski", RESORTS, doc_id),
                           post=post, content=content, guides=in_lang(GUIDES, lang), others=others)


@app.get("/guide")
def guide_list():
    return page("guide_list.html", "/guide", guides=in_lang(GUIDES, current_lang()))


@app.get("/guide/<doc_id>")
def guide_detail(doc_id):
    post, content = render_md(GUIDE_DIR, doc_id)
    post["photo"] = guide_photo(post)
    return render_template("guide_detail.html", path=f"/guide/{doc_id}", alternates=doc_alternates("/guide", GUIDES, doc_id),
                           post=post, content=content, resorts=in_lang(RESORTS, current_lang()))


@app.get("/about")
def about():
    return page("about.html", "/about")


@app.get("/privacy")
def privacy():
    return page("privacy.html", "/privacy")


@app.get("/robots.txt")
def robots():
    return Response(f"User-agent: *\nAllow: /\nSitemap: {SITE_CONFIG['site_url']}/sitemap.xml\n", mimetype="text/plain")


@app.get("/sitemap.xml")
def sitemap():
    base = SITE_CONFIG["site_url"]
    ready = [lang for lang in LANGS if in_lang(RESORTS, lang)]  # 글이 없는 언어의 빈 목록은 알리지 않는다
    pages = [(page_url(p, lang), None) for p in ("/", "/guide", "/about") for lang in ready]
    pages += [(r["link"], r["updated"]) for r in RESORTS]
    pages += [(f"/guide/{g['id']}", g.get("updated") or g["date"]) for g in GUIDES]
    rows = "".join(f"<url><loc>{base}{p}</loc>{f'<lastmod>{d}</lastmod>' if d else ''}</url>" for p, d in pages)
    return Response('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                    + rows + "</urlset>", mimetype="application/xml")


@app.errorhandler(404)
def not_found(_):
    return render_template("404.html", path=None, alternates={}), 404
