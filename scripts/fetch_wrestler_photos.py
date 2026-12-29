"""선수 사진을 **자유 라이선스만** 받아 저장소에 넣는다. 한 번 돌리고 결과를 커밋하는 도구다.

왜 받아 두는가: 홈 급상승 카드는 위키미디어 API 를 브라우저에서 바로 불렀다
(`www/lib/wiki-photos.ts`). 화면마다 사진을 붙이려면 요청이 매번 수십 개라, 한 번 받아
`www/public/wrestlers/` 에 두고 화면은 정적 파일만 읽게 한다.

왜 위키미디어인가: WWE 공식 프로필 사진은 저작물이라 쓰지 않는다. 영어 위키백과 문서의
대표 이미지 중 `pilicense=free` 인 것만 받는다 — 비자유(공정 이용) 사진은 API 가 아예
주지 않는다. 자유 사진이 없는 선수는 **빈 칸으로 둔다**(다른 사진으로 메우지 않는다).

CC BY·BY-SA 는 표기가 조건이다 → 사진마다 작가·라이선스·원본 링크를
`www/lib/wrestler-photos.json` 에 함께 적고, 화면이 그것을 보여 준다.

입력: `[[링네임, 위키 문서 제목], ...]` JSON — 운영 DB `wiki_pageviews` 의 최신 제목
(조회수를 센 그 문서다. 링네임으로 다시 찾으면 동명이인 문서를 집는다).

    select distinct on (wrestler_name) wrestler_name, article_title
      from wiki_pageviews order by wrestler_name, day desc;

실행:

    uv run --no-project --with pillow python scripts/fetch_wrestler_photos.py titles.json
"""

from __future__ import annotations

import io
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image

API = "https://en.wikipedia.org/w/api.php"
COMMONS_FILE = "https://commons.wikimedia.org/wiki/File:"
# 위키미디어 정책: 자동 클라이언트는 식별 가능한 User-Agent 를 보낸다.
UA = "kayfabe-photo-fetch/1.0 (one-off build script)"
SIZE = 400  # 받는 썸네일 긴 변 — 화면 최대 표시가 원 200px 남짓이라 2배
QUALITY = 78
ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "www" / "public" / "wrestlers"
MANIFEST = ROOT / "www" / "lib" / "wrestler-photos.json"

# 받은 뒤 눈으로 걸러 낸 사진. 문서의 「첫 자유 사진」이 본인이 아닐 때가 있다.
EXCLUDE = {
    # 문서 제목이 「Angel」(종교의 천사) 이라 조각상이 왔다 — 조회수 수집도 같은 문서를 센다.
    "Angel": "다른 문서",
    # 본인 사진은 비자유라 빠지고, 문서 안의 1938년 레슬링 사진이 대표로 잡혔다.
    "Liv Morgan": "본인이 아닌 사진",
}


def slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def get(params: dict[str, str]) -> dict:
    q = urllib.parse.urlencode({"format": "json", "formatversion": "2", **params})
    req = urllib.request.Request(f"{API}?{q}", headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def strip_tags(html: str | None) -> str | None:
    if not html:
        return None
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]*>", "", html)).strip()
    return text or None


def main(titles_path: str) -> None:
    pairs: list[list[str]] = json.loads(Path(titles_path).read_text(encoding="utf-8"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    manifest: dict[str, dict] = {}
    missing: list[str] = []

    for i in range(0, len(pairs), 40):  # API 제목 한도 50 아래로
        chunk = pairs[i : i + 40]
        data = get(
            {
                "action": "query",
                "redirects": "1",
                "prop": "pageimages",
                "piprop": "thumbnail|name",
                "pithumbsize": str(SIZE),
                "pilicense": "free",
                "titles": "|".join(t for _, t in chunk),
            }
        )["query"]
        forward = {
            s["from"]: s["to"]
            for s in data.get("normalized", []) + data.get("redirects", [])
        }
        pages = {p["title"]: p for p in data.get("pages", [])}

        hits: dict[str, tuple[str, str]] = {}
        for name, title in chunk:
            if name in EXCLUDE:
                missing.append(name)
                continue
            cur = title
            for _ in range(3):
                cur = forward.get(cur, cur)
            page = pages.get(cur, {})
            if page.get("pageimage") and page.get("thumbnail", {}).get("source"):
                hits[name] = (page["pageimage"], page["thumbnail"]["source"])
            else:
                missing.append(name)

        files = sorted({f for f, _ in hits.values()})
        meta: dict[str, dict] = {}
        for j in range(0, len(files), 40):
            info = get(
                {
                    "action": "query",
                    "prop": "imageinfo",
                    "iiprop": "extmetadata",
                    "iiextmetadatafilter": "Artist|LicenseShortName|LicenseUrl",
                    "titles": "|".join(f"File:{f}" for f in files[j : j + 40]),
                }
            )["query"]
            for p in info.get("pages", []):
                ext = (p.get("imageinfo") or [{}])[0].get("extmetadata", {})
                key = p["title"].removeprefix("File:").replace(" ", "_")
                meta[key] = {
                    "artist": strip_tags(ext.get("Artist", {}).get("value")),
                    "license": strip_tags(ext.get("LicenseShortName", {}).get("value")),
                    "licenseUrl": strip_tags(ext.get("LicenseUrl", {}).get("value")),
                }

        for name, (file, src) in hits.items():
            credit = meta.get(file.replace(" ", "_"), {})
            if not credit.get("license"):
                # 라이선스를 확인 못 한 사진은 표기 조건을 지킬 수 없다 → 받지 않는다.
                missing.append(name)
                continue
            req = urllib.request.Request(src, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as r:
                img = Image.open(io.BytesIO(r.read())).convert("RGB")
            slug = slugify(name)
            img.save(OUT_DIR / f"{slug}.webp", "WEBP", quality=QUALITY, method=6)
            manifest[name] = {
                "src": f"/wrestlers/{slug}.webp",
                "filePage": f"{COMMONS_FILE}{urllib.parse.quote(file)}",
                **credit,
            }
            time.sleep(0.2)  # 업로드 서버에 예의

    MANIFEST.write_text(
        json.dumps(dict(sorted(manifest.items())), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"사진 {len(manifest)}명 · 없음 {len(missing)}명")
    print("없음:", ", ".join(sorted(missing)))


if __name__ == "__main__":
    main(sys.argv[1])
