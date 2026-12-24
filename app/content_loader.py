"""글과 지도 데이터를 읽고, 언어별 주소를 만든다."""

from __future__ import annotations

import json
import re
from pathlib import Path

import frontmatter
import markdown
from flask import abort, render_template, request

from .config import SITE_CONFIG
from .i18n import T

ROOT = Path(__file__).parent
CONTENT_DIR = ROOT / "content"
GUIDE_DIR = CONTENT_DIR / "guides"

LANGS = tuple(T)
DEFAULT_LANG = SITE_CONFIG["default_lang"]
DOC_ID = re.compile(rf"([a-z0-9_]+)_({'|'.join(LANGS)})")

CACHED_DATA = json.loads((ROOT / "static/json/items_data.json").read_text(encoding="utf-8"))
RESORTS = CACHED_DATA[SITE_CONFIG["data_key"]]
PHOTOS = json.loads((ROOT / "static/json/photos.json").read_text(encoding="utf-8"))  # "<place_id>/<n>": 저장한 사진과 출처


def photo_of(place_id, n=0):
    """그 장소의 n번째 가로 사진. 없으면 None이고 화면은 사진 자리를 그리지 않는다."""
    return PHOTOS.get(f"{place_id}/{n}")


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


def page(template, path, **kw):
    """글이 아닌 화면. path는 대표 주소, alternates는 언어별 주소."""
    return render_template(template, path=page_url(path, current_lang()), alternates=page_alternates(path), **kw)


def share_context(doc_id, title, path, lang):
    """공유 버튼과 좋아요에 쓰는 값. 미리보기 전용 /card/ 화면이 없어 X에도 글 주소를 그대로 보낸다."""
    url = SITE_CONFIG["site_url"] + path
    return {"share_id": doc_id, "share_url": url, "share_url_x": url, "share_tweet": f"{title} | {SITE_CONFIG['site_name']}",
            "share_lang": lang, "reaction_slug": doc_id, "reaction_lang": lang}
