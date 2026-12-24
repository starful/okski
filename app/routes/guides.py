"""가이드 목록과 가이드 화면."""

from __future__ import annotations

from flask import Blueprint, render_template

from ..content_loader import (
    GUIDE_DIR,
    GUIDES,
    RESORTS,
    current_lang,
    doc_alternates,
    guide_photo,
    in_lang,
    page,
    render_md,
    share_context,
)

guides_bp = Blueprint("guides", __name__)


@guides_bp.get("/guide")
def guide_list():
    return page("guide_list.html", "/guide", guides=in_lang(GUIDES, current_lang()))


@guides_bp.get("/guide/<doc_id>")
def guide_detail(doc_id):
    post, content = render_md(GUIDE_DIR, doc_id)
    post["photo"] = guide_photo(post)
    lang = current_lang()
    return render_template("guide_detail.html", path=f"/guide/{doc_id}", alternates=doc_alternates("/guide", GUIDES, doc_id),
                           post=post, content=content, resorts=in_lang(RESORTS, lang),
                           **share_context(doc_id, post["title"], f"/guide/{doc_id}", lang))
