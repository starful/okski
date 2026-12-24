"""스키장 화면과 지도 데이터."""

from __future__ import annotations

from flask import Blueprint, jsonify, render_template

from ..content_loader import (
    CACHED_DATA,
    CONTENT_DIR,
    GUIDES,
    RESORTS,
    current_lang,
    doc_alternates,
    in_lang,
    photo_of,
    render_md,
    share_context,
)

ski_bp = Blueprint("ski", __name__)


@ski_bp.get("/api/resorts")
def api_resorts():
    resorts = [{**r, "photo": photo_of(r["place_id"])} for r in in_lang(RESORTS, current_lang())]
    return jsonify({**CACHED_DATA, "resorts": resorts})


@ski_bp.get("/ski/<doc_id>")
def item_detail(doc_id):
    post, content = render_md(CONTENT_DIR, doc_id)
    lang = current_lang()
    others = [r for r in in_lang(RESORTS, lang) if r["id"] != doc_id][:3]
    return render_template("detail.html", path=f"/ski/{doc_id}", alternates=doc_alternates("/ski", RESORTS, doc_id),
                           post=post, content=content, guides=in_lang(GUIDES, lang), others=others,
                           **share_context(doc_id, post["title"], f"/ski/{doc_id}", lang))
