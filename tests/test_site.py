import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "script")]
import app as site  # noqa: E402
import build_data  # noqa: E402

c = site.app.test_client()
PAGES = ["/", "/guide", "/about", "/privacy"] + [r["link"] for r in site.RESORTS] + [f"/guide/{g['id']}" for g in site.GUIDES]


def test_pages():
    for p in PAGES:
        r = c.get(p)
        assert r.status_code == 200, p
        assert len(re.findall(r"<h1[ >]", r.text)) == 1, p
        assert f'<link rel="canonical" href="https://okski.net{p}">' in r.text


def test_internal_links_and_images_resolve():
    for p in PAGES:
        for url in set(re.findall(r'(?:href|src)="(/[^"]*)"', c.get(p).text)):
            assert c.get(url).status_code == 200, (p, url)


def test_items_json_matches_markdown():
    saved = json.loads((ROOT / "app/static/json/items_data.json").read_text())
    assert saved == json.loads(json.dumps(build_data.build(), default=str))


def test_every_filter_has_a_resort():
    for b in site.SITE_CONFIG["filter_buttons"][1:]:
        assert any(b["theme"] in r["categories"] for r in site.RESORTS), b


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


def test_place_photos_are_never_stored():
    data = json.loads((ROOT / "app/static/json/items_data.json").read_text())
    ids = [r["place_id"] for r in data["resorts"]]
    assert len(set(ids)) == len(ids) and all(i.startswith("ChIJ") for i in ids)
    home = c.get("/").text
    assert all(f'data-place-id="{i}"' in home for i in ids)
    for r in data["resorts"]:
        assert f'data-place-id="{r["place_id"]}" data-n="0"' in c.get(r["link"]).text
    for g in site.GUIDES:
        assert f'data-place-id="{g["photo"]["place_id"]}"' in c.get(f"/guide/{g['id']}").text
    for f in (ROOT / "app").rglob("*"):
        if f.is_file() and f.suffix in {".md", ".json", ".html"}:
            assert "googleusercontent.com" not in f.read_text() and "/photos/" not in f.read_text(), f


def test_video_shows_only_when_the_page_has_one(monkeypatch):
    real = site.render_md
    monkeypatch.setattr(site, "render_md", lambda *a: ({**real(*a)[0], "youtube_id": None}, real(*a)[1]))
    assert "youtube-nocookie" not in c.get("/ski/gala_yuzawa_ko").text
    monkeypatch.setattr(site, "render_md", lambda *a: ({**real(*a)[0], "youtube_id": "abcdefghijk"}, real(*a)[1]))
    assert "youtube-nocookie.com/embed/abcdefghijk" in c.get("/ski/gala_yuzawa_ko").text
