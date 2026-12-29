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
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image

API = "https://en.wikipedia.org/w/api.php"
COMMONS_API = "https://commons.wikimedia.org/w/api.php"
COMMONS_FILE = "https://commons.wikimedia.org/wiki/File:"
# 위키미디어 정책: 자동 클라이언트는 식별 가능한 User-Agent 를 보낸다.
UA = "kayfabe-photo-fetch/1.0 (one-off build script)"
SIZE = 400  # 받는 썸네일 긴 변 — 화면 최대 표시가 원 200px 남짓이라 2배
QUALITY = 78
ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "www" / "public" / "wrestlers"
MANIFEST = ROOT / "www" / "lib" / "wrestler-photos.json"

# 문서 대표 사진 대신 Commons 파일을 직접 지정한다 — 대표 사진이 비자유라 빠졌거나 본인이
# 아닐 때. 넣기 전에 파일 페이지에서 본인인지·자유 라이선스인지 눈으로 확인한다.
PINNED = {
    # 문서 「Angel」(종교의 천사) 의 조각상이 잡혔다.
    "Angel": "Angel Garza, WrestleMania XL.jpg",
    # 본인 사진은 비자유라 빠지고 문서 안의 1938년 레슬링 사진이 대표로 잡혔다.
    "Liv Morgan": "Liv Morgan August 2024 (cropped).jpg",
    "Lizzy Rain": "Lizzy Rain in September 2026.webp",
    "Lola Vice": "Lola Vice 2026.jpg",
    # 설명이 「Wrestler」 뿐이지만 프랑스어 위키백과 Kiana James 문서의 대표 사진이다.
    "Kiana James": "Kiana james.jpg",
    # ── 2026-12-29: 대표 사진이 타 단체·사복 행사 사진이라 WWE 무대 사진으로 바꿨다 ──
    "AJ Lee": "AJ Lee on the ropes (cropped).jpg",
    "Austin Theory": "Austin Theory - WWE Live Birmingham April 2023 (cropped).jpg",
    "Becky Lynch": "Becky Lynch 2024 (cropped).jpg",
    "Big Cass": "Big Cass May 2018.jpg",
    "Brie Bella": "Brie Bella WM Axxess 2015.jpg",
    "CM Punk": "CM Punk RR25 (cropped).jpg",
    "Chelsea Green": "Chelsea Green RR25 (1) (cropped) (cropped).jpg",
    "Damian Priest": "Damian Priest WHC - WWE Live Birmingham April 2024 (cropped).jpg",
    "Jade Cargill": "Jade Cargill WrestleMania XL (cropped).jpg",
    "Joe Hendry": "Joe Hendry RR25.jpg",
    "Kevin Owens": "Kevin Owens RR25.jpg",
    "Lash Legend": "Lash Legend at FOS 2026 (cropped).png",
    "Logan Paul": "Logan Paul RR25 (cropped).jpg",
    "Matt Cardona": "Zack Ryder in April 2016 (cropped).jpg",
    "Nikki Bella": "Nikki Bella RR25 2 (cropped).jpg",
    "Paige": "Saraya Bevis 2018 (cropped).jpg",
    "Rey Mysterio": "Rey Mysterio RR25.jpg",
    "Rusev": "AlexanderRusevApril2014(cropped).png",
    "Stephanie Vaquer": "Stephanie Vaquer RR25.jpg",
    "Tiffany Stratton": "Tiffany Stratton Army 250 Celebration (16) (cropped).jpg",
}


def slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def get(params: dict[str, str], api: str = API) -> dict:
    q = urllib.parse.urlencode({"format": "json", "formatversion": "2", **params})
    req = urllib.request.Request(f"{api}?{q}", headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def strip_tags(html: str | None) -> str | None:
    if not html:
        return None
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]*>", "", html)).strip()
    return text or None


def credit_of(ext: dict) -> dict[str, str | None]:
    return {
        "artist": strip_tags(ext.get("Artist", {}).get("value")),
        "license": strip_tags(ext.get("LicenseShortName", {}).get("value")),
        "licenseUrl": strip_tags(ext.get("LicenseUrl", {}).get("value")),
    }


def save(name: str, file: str, src: str, credit: dict) -> dict:
    req = urllib.request.Request(src, headers={"User-Agent": UA})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                img = Image.open(io.BytesIO(r.read())).convert("RGB")
            break
        except urllib.error.HTTPError as e:
            # 업로드 서버는 몰아 받으면 429 를 낸다 — 물러났다가 다시.
            if e.code != 429 or attempt == 4:
                raise
            time.sleep(10 * (attempt + 1))
    slug = slugify(name)
    img.save(OUT_DIR / f"{slug}.webp", "WEBP", quality=QUALITY, method=6)
    time.sleep(0.2)  # 업로드 서버에 예의
    return {
        "src": f"/wrestlers/{slug}.webp",
        "filePage": f"{COMMONS_FILE}{urllib.parse.quote(file.replace(' ', '_'))}",
        **credit,
    }


def fetch_pinned(names: list[str]) -> tuple[dict[str, dict], list[str]]:
    """`PINNED` 의 파일을 Commons 에서 바로 받는다."""
    manifest: dict[str, dict] = {}
    missing: list[str] = []
    files = {f"File:{PINNED[n]}": n for n in names}
    data = get(
        {
            "action": "query",
            "prop": "imageinfo",
            "iiprop": "url|extmetadata",
            "iiurlwidth": str(SIZE),
            "iiextmetadatafilter": "Artist|LicenseShortName|LicenseUrl",
            "titles": "|".join(files),
        },
        api=COMMONS_API,
    )["query"]
    forward = {s["from"]: s["to"] for s in data.get("normalized", [])}
    pages = {p["title"]: p for p in data.get("pages", [])}
    for title, name in files.items():
        info = (pages.get(forward.get(title, title), {}).get("imageinfo") or [{}])[0]
        credit = credit_of(info.get("extmetadata", {}))
        if not credit["license"] or not info.get("thumburl"):
            missing.append(name)
            continue
        manifest[name] = save(name, PINNED[name], info["thumburl"], credit)
    return manifest, missing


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
            if name in PINNED:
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
                meta[key] = credit_of(ext)

        for name, (file, src) in hits.items():
            credit = meta.get(file.replace(" ", "_"), {})
            if not credit.get("license"):
                # 라이선스를 확인 못 한 사진은 표기 조건을 지킬 수 없다 → 받지 않는다.
                missing.append(name)
                continue
            manifest[name] = save(name, file, src, credit)

    pinned, pinned_missing = fetch_pinned([n for n, _ in pairs if n in PINNED])
    manifest.update(pinned)
    missing += pinned_missing

    MANIFEST.write_text(
        json.dumps(dict(sorted(manifest.items())), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"사진 {len(manifest)}명 · 없음 {len(missing)}명")
    print("없음:", ", ".join(sorted(missing)))


if __name__ == "__main__":
    main(sys.argv[1])
