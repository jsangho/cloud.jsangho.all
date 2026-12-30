"""자유 사진이 없는 선수의 wwe.com 프로필 사진 **주소**를 모은다. 파일은 받지 않는다.

왜 주소만인가: WWE 프로필 사진은 저작물이라 받아서 우리 도메인에 올리지 않는다. 화면은
wwe.com 서버의 이미지를 그대로 불러오고(핫링크), 누르면 그 선수의 wwe.com 프로필로 간다.
자유 라이선스 사진이 있는 선수는 이 목록에 넣지 않는다 — 그쪽이 우선이다.

입력: 이름 목록 JSON(`["Thea Hail", ...]`). 출력: `www/lib/wrestler-photos-wwe.json`.
wwe.com 이 프로필 사진을 바꾸면 옛 주소가 죽을 수 있다 — 가끔 다시 돌린다.

    uv run --no-project python scripts/fetch_wwe_profile_photos.py names.json
"""

from __future__ import annotations

import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "www" / "lib" / "wrestler-photos-wwe.json"
BASE = "https://www.wwe.com"
UA = "Mozilla/5.0 (compatible; kayfabe-photo-fetch/1.0)"
# 프로필 사진 파생 크기 중 원 하나(최대 200px 남짓)에 맞는 것.
STYLE = "talent_champion_m"
# 파일 이름은 `_PROFILE`·`_Profile`·`_profile` 에 해시가 붙기도 한다.
PROFILE = re.compile(
    r'/f/styles/talent_champion_[a-z]+/public/([^"\s?]+?_profile[^"\s?/]*\.(?:png|jpe?g|webp))',
    re.I,
)

# 링네임에서 슬러그가 바로 나오지 않는 선수.
SLUGS = {
    'Channing "Stacks" Lorenzo': "channing-stacks-lorenzo",
}
# 프로필이 있는 자리 — 신인 일부는 /superstars/ 가 아니라 NXT 쇼 아래에 있다.
PATHS = ("superstars", "shows/wwenxt")

# wwe.com 프로필이 없어 눈으로 골라 둔 사진(2026-12-29). 경기 예고 그래픽은 가로로 길어
# `position`(CSS object-position)으로 그 선수 쪽 끝을 보여 준다.
MANUAL = {
    # WWE Evolve 소속 — wwe.com 프로필이 없다. WWE ID(리크루트 사이트) 선수 사진.
    "Cappuccino Jones": {
        "src": "https://recruit.wwe.com/f/2024-11/WWE_ID_Talent_Images_550x420_CappucinoJones.jpg",
        "filePage": "https://recruit.wwe.com/wwe-id",
    },
    # WWE Evolve — wwe.com 프로필이 없다. WWE ID 선수 사진의 「Gal」(2026-12-30).
    "It's GAL": {
        "src": "https://recruit.wwe.com/f/2024-11/WWE_ID_Talent_Images_550x420_Gal.jpg",
        "filePage": "https://recruit.wwe.com/wwe-id",
    },
    # 「Parker vs Diggs」 예고 그래픽의 오른쪽. 4인 경기 그래픽(Rain·Dame·Thea Hail 과 함께)
    # 에도 같은 사람이 있어 본인으로 특정했다.
    "Layla Diggs": {
        "src": f"{BASE}/f/styles/og_image/public/2026/05/20260519_NXT_Match_ParkerDiggs_16x9_tonight.jpg",
        "filePage": f"{BASE}/shows/wwenxt/2026-05-26/parker-diggs",
        "position": "100% 0%",
    },
    # 프로필 페이지가 비공개(403)라 데뷔전 하이라이트 영상 대표 이미지(1920x1080)에서 얼굴만
    # 키운다 — 어두운 머리가 본인이고 상대는 금발의 Skylar Raye(프로필로 대조했다).
    "Reina Volcán": {
        "src": f"{BASE}/f/video/thumb/2026/07/dchinxt923_04_yt_rev_1.jpg",
        "filePage": f"{BASE}/videos/reina-volcan-dominates-in-her-nxt-debut-nxt-highlights-july-21-2026",
        # 원본 픽셀 (560, 0) 에서 520x520
        "crop": {"x": 29.17, "y": 0, "w": 27.08, "h": 48.15},
    },
    # 「Wilder vs Carver」 예고 그래픽의 왼쪽(「Wilder vs Naraku」 그래픽도 왼쪽이 같은 사람).
    "Tate Wilder": {
        "src": f"{BASE}/f/styles/og_image/public/2026/05/20260512_NXT_Match_WilderCarver_16x9_Tonight.jpg",
        "filePage": f"{BASE}/shows/wwenxt/2026-05-19/wilder-carver",
        "position": "0% 0%",
    },
}


def slugify(name: str) -> str:
    ascii_name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", ascii_name.lower()).strip("-")


def fetch(url: str) -> str | None:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            # 앞단 CDN 이 가끔 403·429 를 낸다 — 물러났다가 다시.
            if e.code not in (403, 429):
                raise
            if attempt == 3:
                return None  # 계속 막히는 페이지는 못 찾은 것으로 둔다
            time.sleep(15 * (attempt + 1))
    return None


def main(names_path: str) -> None:
    names: list[str] = json.loads(Path(names_path).read_text(encoding="utf-8"))
    out: dict[str, dict] = {}
    missing: list[str] = []
    for name in names:
        if name in MANUAL:
            out[name] = {
                "artist": "WWE",
                "license": None,
                "licenseUrl": None,
                "source": "wwe",
            }
            out[name].update(MANUAL[name])
            continue
        slug = SLUGS.get(name, slugify(name))
        m = None
        for path in PATHS:
            profile = f"{BASE}/{path}/{slug}"
            m = PROFILE.search(fetch(profile) or "")
            time.sleep(1.0)
            if m:
                break
        if not m:
            missing.append(name)
        else:
            out[name] = {
                "src": f"{BASE}/f/styles/{STYLE}/public/{m.group(1)}",
                "filePage": profile,
                "artist": "WWE",
                "license": None,
                "licenseUrl": None,
                "source": "wwe",
            }
    OUT.write_text(
        json.dumps(dict(sorted(out.items())), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"프로필 사진 {len(out)}명 · 못 찾음 {len(missing)}명")
    print("못 찾음:", ", ".join(missing))


if __name__ == "__main__":
    main(sys.argv[1])
