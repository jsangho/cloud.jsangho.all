"""레슬링 매체 RSS 헤드라인을 `wrestling_headlines`에 쌓는다 — 급상승의 「왜 떴나」.

피드가 이틀~닷새치뿐이라 서버 크론이 여섯 시간마다 돌린다. 이미 있는 링크는
건너뛰므로 몇 번 돌려도 같다. 기본은 드라이런이고 `--apply`여야 쓴다.

    cd fastapi
    PYTHONUTF8=1 PYTHONPATH=apps:. uv run python \\
        apps/kayfabe/scripts/collect_wrestling_headlines.py [--apply]
"""

from __future__ import annotations

import sys
from pathlib import Path

_APPS_DIR = Path(__file__).resolve().parents[2]
if str(_APPS_DIR) not in sys.path:
    sys.path.insert(0, str(_APPS_DIR))

import asyncio  # noqa: E402

import kayfabe.adapter.inbound.api.v1.ple_events_router  # noqa: F401,E402
from core.matrix.grid_oracle_database_manager import AsyncSessionLocal  # noqa: E402
from kayfabe.adapter.outbound.collectors.headline_feed_collector import (  # noqa: E402
    FEEDS,
    HeadlineFeedCollector,
)
from kayfabe.adapter.outbound.pg.riser_evidence_pg_repository import (  # noqa: E402
    RiserEvidencePgRepository,
)

EXIT_NO_DATABASE = 4
EXIT_ALL_FEEDS_FAILED = 5


async def main(*, apply: bool) -> int:
    headlines, failed = await HeadlineFeedCollector().fetch_all()
    print(
        f"피드 {len(FEEDS) - len(failed)}/{len(FEEDS)}곳 · 헤드라인 {len(headlines)}건"
    )
    for url in failed:
        print(f"  실패: {url}")
    if len(failed) == len(FEEDS):
        return EXIT_ALL_FEEDS_FAILED
    if not apply:
        for h in sorted(headlines, key=lambda x: x.published_at, reverse=True)[:5]:
            print(f"  {h.published_at:%Y-%m-%d %H:%M} | {h.source} | {h.title[:80]}")
        print("드라이런 — 쓰지 않았습니다(--apply).")
        return 0
    if AsyncSessionLocal is None:
        print("DATABASE_URL이 비어 있습니다 — 더미 모드에서는 쓸 수 없습니다.")
        return EXIT_NO_DATABASE
    async with AsyncSessionLocal() as session:
        added = await RiserEvidencePgRepository(session).add_new(headlines)
        await session.commit()
    print(f"새 헤드라인 {added}건을 넣었습니다.")
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main(apply="--apply" in sys.argv[1:])))
