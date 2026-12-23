"""첫 화면, 소개, 개인정보, 이용약관."""

from __future__ import annotations

from flask import Blueprint

from ..content_loader import GUIDES, RESORTS, current_lang, filter_buttons, in_lang, page

pages_bp = Blueprint("pages", __name__)


@pages_bp.get("/")
def index():
    lang = current_lang()
    resorts = in_lang(RESORTS, lang)
    buttons = filter_buttons(lang)
    for b in buttons:
        b["count"] = sum(b["theme"] in ("all", *r["categories"]) for r in resorts)
    return page("index.html", "/", guides=in_lang(GUIDES, lang)[:3], resorts=resorts, buttons=buttons)


@pages_bp.get("/about")
def about():
    return page("about.html", "/about")


@pages_bp.get("/privacy")
def privacy():
    return page("privacy.html", "/privacy")


@pages_bp.get("/terms")
def terms():
    return page("terms.html", "/terms")
