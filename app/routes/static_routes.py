"""robots.txt와 사이트맵."""

from __future__ import annotations

from flask import Blueprint, Response

from ..config import SITE_CONFIG
from ..content_loader import GUIDES, LANGS, RESORTS, in_lang, page_url

static_bp = Blueprint("static_routes", __name__)


@static_bp.get("/robots.txt")
def robots():
    return Response(f"User-agent: *\nAllow: /\nSitemap: {SITE_CONFIG['site_url']}/sitemap.xml\n", mimetype="text/plain")


@static_bp.get("/sitemap.xml")
def sitemap():
    base = SITE_CONFIG["site_url"]
    ready = [lang for lang in LANGS if in_lang(RESORTS, lang)]  # 글이 없는 언어의 빈 목록은 알리지 않는다
    pages = [(page_url(p, lang), None) for p in ("/", "/guide", "/about") for lang in ready]
    pages += [(r["link"], r["updated"]) for r in RESORTS]
    pages += [(f"/guide/{g['id']}", g.get("updated") or g["date"]) for g in GUIDES]
    rows = "".join(f"<url><loc>{base}{p}</loc>{f'<lastmod>{d}</lastmod>' if d else ''}</url>" for p, d in pages)
    return Response('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                    + rows + "</urlset>", mimetype="application/xml")
