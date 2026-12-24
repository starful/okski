"""OKSki. oktemplate과 같은 구조: 지도 첫 화면, /ski/<id>_<lang> 상세, /guide 목록, /guide/<id>_<lang>.

언어: 글은 파일 이름 끝의 언어를 따른다. 첫 화면, /guide, /about, /privacy, /terms는 ?lang=en, ?lang=ja이고 없으면 한국어다.
"""
import os
from pathlib import Path

import frontmatter  # noqa: F401  (tests read it from here)
from flask import Flask, redirect, render_template, request
from flask_compress import Compress

from .config import FAMILY_SITE_ID, SITE_CONFIG
from .content_loader import (  # noqa: F401  (tests read these from here)
    CACHED_DATA,
    CONTENT_DIR,
    DEFAULT_LANG,
    DOC_ID,
    GUIDE_DIR,
    GUIDES,
    LANGS,
    RESORTS,
    current_lang,
    family_sites,
    filter_buttons,
    in_lang,
    page_url,
    photo_of,
)
from .i18n import LOCALES, T
from .reactions import reactions_bp
from .routes import register_routes

LIVE = os.getenv("OKSKI_LIVE") == "1"
MAPS_KEY = os.getenv("GOOGLE_MAPS_API_KEY", "").strip()

app = Flask(__name__)
Compress(app)
app.register_blueprint(reactions_bp)
register_routes(app)


@app.context_processor
def shared():
    lang = current_lang()
    return {"site": SITE_CONFIG, "live": LIVE, "total_items": len(in_lang(RESORTS, lang)), "last_updated": CACHED_DATA["last_updated"],
            "lang": lang, "t": T[lang], "langs": LANGS, "locales": LOCALES, "url": lambda p: page_url(p, lang),
            "family_sites": family_sites(lang), "maps_key": MAPS_KEY, "photo_of": photo_of}


@app.before_request
def one_url_per_page():
    """기본 언어를 ?lang으로 부르면 짧은 주소로 보낸다."""
    if request.path in ("/", "/guide", "/about", "/privacy", "/terms") and request.args.get("lang") == DEFAULT_LANG:
        rest = "&".join(p for p in request.query_string.decode().split("&") if p != f"lang={DEFAULT_LANG}")
        return redirect(request.path + (f"?{rest}" if rest else ""), 301)


@app.after_request
def headers(resp):
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    if not LIVE:
        resp.headers["X-Robots-Tag"] = "noindex"
    return resp


@app.errorhandler(404)
def not_found(_):
    return render_template("404.html", path=None, alternates={}), 404


# Anonymous visit log for Starful HQ「이용자 보기」
try:
    from visitkit.flask_api import register_visitlog
except ImportError:
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from visitkit.flask_api import register_visitlog
register_visitlog(app, site_id=FAMILY_SITE_ID, db_path=Path(__file__).resolve().parents[1] / "data" / "visitlog.sqlite3")
