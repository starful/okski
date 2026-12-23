"""OKSki. oktemplate과 같은 구조: 지도 첫 화면, /ski/<id> 상세, /guide 목록, /guide/<id>."""
import json
import os
import re
from pathlib import Path

import frontmatter
import markdown
from flask import Flask, Response, abort, jsonify, render_template
from flask_compress import Compress

from .config import SITE_CONFIG

ROOT = Path(__file__).parent
CONTENT_DIR = ROOT / "content"
GUIDE_DIR = CONTENT_DIR / "guides"
LIVE = os.getenv("OKSKI_LIVE") == "1"
MAPS_KEY = os.getenv("GOOGLE_MAPS_API_KEY", "").strip()

app = Flask(__name__)
Compress(app)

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
    if not re.fullmatch(r"[a-z0-9_]+", doc_id):
        abort(404)
    path = folder / f"{doc_id}.md"
    if not path.exists():
        abort(404)
    post = frontmatter.load(path)
    html = markdown.markdown(post.content, extensions=["tables", "sane_lists"])
    html = html.replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>")
    return {**post.metadata, "id": doc_id}, html


@app.context_processor
def shared():
    return {"site": SITE_CONFIG, "live": LIVE, "total_items": len(RESORTS),
            "last_updated": CACHED_DATA["last_updated"], "lang": "ko", "maps_key": MAPS_KEY}


@app.after_request
def headers(resp):
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    if not LIVE:
        resp.headers["X-Robots-Tag"] = "noindex"
    return resp


@app.get("/")
def index():
    counts = {b["theme"]: sum(b["theme"] in r["categories"] for r in RESORTS) for b in SITE_CONFIG["filter_buttons"]}
    counts["all"] = len(RESORTS)
    return render_template("index.html", path="/", guides=GUIDES[:3], resorts=RESORTS, counts=counts)


@app.get("/api/resorts")
def api_resorts():
    return jsonify(CACHED_DATA)


@app.get("/ski/<item_id>")
def item_detail(item_id):
    post, content = render_md(CONTENT_DIR, item_id)
    others = [r for r in RESORTS if r["id"] != item_id][:3]
    return render_template("detail.html", path=f"/ski/{item_id}", post=post, content=content,
                           guides=GUIDES, others=others)


@app.get("/guide")
def guide_list():
    return render_template("guide_list.html", path="/guide", guides=GUIDES)


@app.get("/guide/<guide_id>")
def guide_detail(guide_id):
    post, content = render_md(GUIDE_DIR, guide_id)
    post["photo"] = guide_photo(post)
    return render_template("guide_detail.html", path=f"/guide/{guide_id}", post=post, content=content, resorts=RESORTS)


@app.get("/about")
def about():
    return render_template("about.html", path="/about")


@app.get("/privacy")
def privacy():
    return render_template("privacy.html", path="/privacy")


@app.get("/robots.txt")
def robots():
    return Response(f"User-agent: *\nAllow: /\nSitemap: {SITE_CONFIG['site_url']}/sitemap.xml\n", mimetype="text/plain")


@app.get("/sitemap.xml")
def sitemap():
    base = SITE_CONFIG["site_url"]
    pages = [("/", None), ("/guide", None), ("/about", None)]
    pages += [(r["link"], r["updated"]) for r in RESORTS]
    pages += [(f"/guide/{g['id']}", g.get("updated") or g["date"]) for g in GUIDES]
    rows = "".join(f"<url><loc>{base}{p}</loc>{f'<lastmod>{d}</lastmod>' if d else ''}</url>" for p, d in pages)
    return Response('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                    + rows + "</urlset>", mimetype="application/xml")


@app.errorhandler(404)
def not_found(_):
    return render_template("404.html", path=None), 404
