"""app/content/*.md → app/static/json/items_data.json (지도와 목록이 읽는 데이터)."""
import json
import re
from pathlib import Path

import frontmatter

APP = Path(__file__).resolve().parents[1] / "app"
FIELDS = ("lang", "title", "lat", "lng", "categories", "place_id", "address", "access", "day_cost", "summary")


def build():
    items = []
    for path in sorted((APP / "content").glob("*.md")):
        post = frontmatter.load(path)
        missing = [k for k in FIELDS + ("date", "checked", "sources") if not post.get(k)]
        if missing:
            raise SystemExit(f"{path.name}: {missing} 없음")
        name = re.fullmatch(r"[a-z0-9_]+_(ko|en|ja)", path.stem)
        if not name or name[1] != post["lang"]:
            raise SystemExit(f"{path.name}: 파일 이름은 <id>_<lang>.md이고 lang과 같아야 함")
        items.append({"id": path.stem, "link": f"/ski/{path.stem}", "order": post.get("order", 99),
                      "published": str(post["date"]), "updated": str(post.get("updated") or post["date"]),
                      **{k: post[k] for k in FIELDS}})
    items.sort(key=lambda i: (i["order"], i["id"]))
    # 빌드한 날이 아니라 글이 실제로 바뀐 날
    data = {"last_updated": max(i["updated"] for i in items), "total_count": len({i["place_id"] for i in items}), "resorts": items}
    out = APP / "static/json/items_data.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return data


if __name__ == "__main__":
    data = build()
    print(f"완료: 스키장 {data['total_count']}곳, 글 {len(data['resorts'])}개")
