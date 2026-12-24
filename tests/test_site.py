import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "script")]
import app as site  # noqa: E402
import app.routes.ski as ski_routes  # noqa: E402
import build_data  # noqa: E402

c = site.app.test_client()
PAGES = [site.page_url(p, lang) for p in ("/", "/guide", "/about", "/privacy", "/terms") for lang in site.LANGS] + [r["link"] for r in site.RESORTS] + [f"/guide/{g['id']}" for g in site.GUIDES]


def test_pages():
    for p in PAGES:
        r = c.get(p)
        assert r.status_code == 200, p
        assert len(re.findall(r"<h1[ >]", r.text)) == 1, p
        assert f'<link rel="canonical" href="https://okski.net{p}">' in r.text


def test_internal_links_and_images_resolve():
    for p in PAGES:
        for url in set(re.findall(r'(?:href|src)="(/[^"]*)"', c.get(p).text)):
            assert c.get(url.replace("&amp;", "&")).status_code == 200, (p, url)


def test_items_json_matches_markdown():
    saved = json.loads((ROOT / "app/static/json/items_data.json").read_text())
    assert saved == json.loads(json.dumps(build_data.build(), default=str))


def test_every_filter_has_a_resort():
    for lang in {r["lang"] for r in site.RESORTS}:
        for b in site.filter_buttons(lang)[1:]:
            assert any(b["theme"] in r["categories"] for r in site.in_lang(site.RESORTS, lang)), b


def test_languages_share_the_same_facts():
    """같은 글의 언어별 파일은 위치, 사진, 날짜가 같고 categories는 같은 줄의 이름을 같은 순서로 쓴다."""
    order = {lang: [x[lang] for x in site.SITE_CONFIG["categories"]] for lang in site.LANGS}
    seen = {}
    for folder in (site.CONTENT_DIR, site.GUIDE_DIR):
        for path in sorted(folder.glob("*.md")):
            m = site.frontmatter.load(path).metadata
            base, lang = site.DOC_ID.fullmatch(path.stem).groups()
            assert m["lang"] == lang, path
            same = [m.get(k) for k in ("lat", "lng", "order", "place_id", "photo_n", "date", "checked")]
            same += [[order[lang].index(x) for x in m.get("categories", [])], (m.get("photo_resort") or "").removesuffix(f"_{lang}")]
            assert seen.setdefault((folder, base), same) == same, path


def test_language_links():
    for p in PAGES:
        t = c.get(p).text
        lang = re.search(r'<html lang="(\w+)"', t)[1]
        alts = dict(re.findall(r'hreflang="([\w-]+)" href="https://okski.net([^"]+)"', t))
        if alts:
            assert alts[lang] == p and alts["x-default"] == alts.get("en", alts.get("ko"))
            for l, u in alts.items():
                assert l == "x-default" or f'<html lang="{l}">' in c.get(u).text, (p, u)
        if lang != "ko":  # 다른 언어 화면에 한글이 남지 않는다
            assert not re.findall(r"[가-힣]+", t), p
        for u in re.findall(r'href="(/(?:ski|guide)/\w+)"', re.sub(r'(?s)<nav class="lang-selector".*?</nav>', "", t)):
            assert u.endswith(f"_{lang}"), (p, u)
    r = c.get("/?lang=ko")
    assert r.status_code == 301 and r.headers["Location"] == "/"
    assert '<html lang="ko">' in c.get("/?lang=xx").text


def test_every_language_has_the_same_text_keys():
    assert len({frozenset(v) for v in site.T.values()}) == 1


def test_noindex_until_live(monkeypatch):
    assert c.get("/").headers["X-Robots-Tag"] == "noindex"
    monkeypatch.setattr(site, "LIVE", True)
    r = c.get("/")
    assert "X-Robots-Tag" not in r.headers and "noindex" not in r.text


def test_analytics_only_when_live(monkeypatch):
    ga = site.SITE_CONFIG["ga_id"]
    assert all("googletagmanager" not in c.get(p).text for p in PAGES)
    monkeypatch.setattr(site, "LIVE", True)
    assert all(c.get(p).text.count(f"gtag/js?id={ga}") == 1 for p in PAGES)


def test_sitemap_404_and_traversal():
    xml = c.get("/sitemap.xml").text
    assert all(f"<loc>https://okski.net{r['link']}</loc>" in xml for r in site.RESORTS)
    for p in ("/nope", "/ski/nope_ko", "/ski/..%2f..%2fconfig", "/guide/README"):
        assert c.get(p).status_code == 404, p


def test_image_context_is_allowlisted():
    for f in (".dockerignore", ".gcloudignore"):
        lines = (ROOT / f).read_text().splitlines()
        assert lines[0] == "*" and "**/.env*" in lines


def test_maps_key_comes_only_from_environment(monkeypatch):
    monkeypatch.setattr(site, "MAPS_KEY", "")
    assert "maps.googleapis.com" not in c.get("/").text
    monkeypatch.setattr(site, "MAPS_KEY", "test-key")
    assert "key=test-key&" in c.get("/").text
    for f in ROOT.glob("**/*"):
        if f.is_file() and not {".venv", ".git", "tmp"} & set(f.parts) and f.suffix in {".py", ".js", ".html", ".md", ".json", ".yaml", ".sh"}:
            assert not re.search(r"AIza[0-9A-Za-z_-]{35}", f.read_text()), f


def test_every_page_shows_its_saved_photo_with_its_credit():
    data = json.loads((ROOT / "app/static/json/items_data.json").read_text())
    ids = [r["place_id"] for r in data["resorts"] if r["lang"] == "ko"]
    assert len(set(ids)) == len(ids) and all(i.startswith("ChIJ") for i in ids)
    pages = [(r["link"], r["place_id"], 0) for r in data["resorts"]] + [(f"/guide/{g['id']}", g["photo"]["place_id"], g["photo"]["n"]) for g in site.GUIDES]
    home = html.unescape(c.get("/").text)
    for path, place, n in pages:
        photo, text = site.photo_of(place, n), html.unescape(c.get(path).text)
        assert photo["url"].startswith("https://storage.googleapis.com/") and photo["url"] in text, path
        assert photo["by"] and all(a["name"] in text and a["url"] in text for a in photo["by"]) and photo["maps"] in text, path
        assert "maps.googleapis.com" not in text, path                    # 지도는 첫 화면에만 있다
    assert all(site.photo_of(i)["url"] in home for i in ids)
    assert all(r["photo"]["url"] for r in c.get("/api/resorts").get_json()["resorts"])


def test_video_shows_only_when_the_page_has_one(monkeypatch):
    real = ski_routes.render_md
    monkeypatch.setattr(ski_routes, "render_md", lambda *a: ({**real(*a)[0], "youtube_id": None}, real(*a)[1]))
    assert "youtube-nocookie" not in c.get("/ski/gala_yuzawa_ko").text
    monkeypatch.setattr(ski_routes, "render_md", lambda *a: ({**real(*a)[0], "youtube_id": "abcdefghijk"}, real(*a)[1]))
    assert "youtube-nocookie.com/embed/abcdefghijk" in c.get("/ski/gala_yuzawa_ko").text


def test_articles_have_share_and_likes():
    for p in [r["link"] for r in site.RESORTS] + [f"/guide/{g['id']}" for g in site.GUIDES]:
        t = c.get(p).text
        assert 'class="share-bar"' in t and 'class="reaction-panel"' in t, p
        assert "/card/" not in t, p
    assert 'class="reaction-panel"' not in c.get("/").text


def test_visit_log_is_closed_without_a_token(monkeypatch):
    for name in ("VISITLOG_HQ_TOKEN", "VISITLOG_SECRET", "SESSION_SECRET"):
        monkeypatch.delenv(name, raising=False)
    assert c.get("/hq/api/users").status_code == 404
    assert "/static/js/visit_track.js" in c.get("/").text
