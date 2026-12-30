"""선수 사진 축소본 — `www/public/wrestlers/w96/`·`w256/` (2026-12-29).

**왜 있나.** 500px 원본을 28~96px 원에 그대로 넣으면 브라우저가 5~18배를 한 번에 줄이면서
잔무늬(젖은 머리카락·문신)가 자글자글하게 깨진다(Roman Reigns 실측). 미리 Lanczos 로 줄인
판을 두고 `srcset` 으로 고르게 한다(`components/wrestler-photo.tsx`). 원본이 목표보다
좁으면 만들지 않는다 — 화면은 그 판이 없는 줄 안다(`lib/wrestler-thumbs.json`).

    uv run --no-project --with pillow python scripts/build_wrestler_thumbs.py

사진을 새로 받으면 다시 돌린다(멱등 — 원본보다 새 축소본은 건너뛴다).
"""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image

WWW = Path(__file__).resolve().parents[1] / "www"
ROOT = WWW / "public" / "wrestlers"
INDEX = WWW / "lib" / "wrestler-thumbs.json"
WIDTHS = (96, 256)


def main() -> None:
    made = 0
    index: dict[str, list[int]] = {}
    for src in sorted(ROOT.glob("*.webp")):
        with Image.open(src) as im:
            im = im.convert("RGB")
            widths = [w for w in WIDTHS if im.width > w]
            for width in widths:
                out = ROOT / f"w{width}" / src.name
                if out.exists() and out.stat().st_mtime >= src.stat().st_mtime:
                    continue
                out.parent.mkdir(exist_ok=True)
                height = round(im.height * width / im.width)
                im.resize((width, height), Image.Resampling.LANCZOS).save(
                    out, "WEBP", quality=85, method=6
                )
                made += 1
            index[f"/wrestlers/{src.name}"] = [*widths, im.width]
    INDEX.write_text(json.dumps(index, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"축소본 {made}장 · 색인 {len(index)}장")


if __name__ == "__main__":
    main()
