"""선수 위키 문서의 **일별 조회수**를 `wiki_pageviews`에 모은다 — 주목도 신호.

1. `wrestlers.name`을 위키 정규 문서로 바꾼다(`wrestler_wiki_titles` · `(wrestler)` 우선).
   고르지 못한 이름은 건너뛰고 보고한다.
2. 문서마다 마지막으로 받은 날 다음 날부터 **어제까지** 받는다(오늘 값은 아직 덜 찼다).
   처음이면 `--days`일 전부터.

예측에 쓸 때는 **대회일 이전 날만** 읽는다(`wiki_pageview_orm` 독스트링).

    cd fastapi
    PYTHONUTF8=1 PYTHONPATH=apps:. uv run python \\
        apps/kayfabe/scripts/collect_wrestler_pageviews.py [--days 90] [--apply]
"""

from __future__ import annotations

import sys
from pathlib import Path

_APPS_DIR = Path(__file__).resolve().parents[2]
if str(_APPS_DIR) not in sys.path:
    sys.path.insert(0, str(_APPS_DIR))

import asyncio  # noqa: E402
from datetime import date, timedelta  # noqa: E402

import kayfabe.adapter.inbound.api.v1.ple_events_router  # noqa: F401,E402
from core.matrix.grid_oracle_database_manager import AsyncSessionLocal  # noqa: E402
from kayfabe.adapter.outbound.collectors.wikimedia_pageview_collector import (  # noqa: E402
    WikimediaPageviewCollector,
)
from kayfabe.adapter.outbound.pg.wiki_pageview_pg_repository import (  # noqa: E402
    WikiPageviewPgRepository,
)
from kayfabe.app.services.wrestler_wiki_titles import choose_titles  # noqa: E402
from ontology.dependencies.wiki_title_provider import get_wiki_title_port  # noqa: E402

EXIT_USAGE = 2
EXIT_NO_DATABASE = 4
EXIT_TITLES_FAILED = 5
DEFAULT_DAYS = 90
#: Wikimedia REST는 넉넉하지만 한꺼번에 몰지 않는다.
PAUSE_SECONDS = 0.2


async def main(*, apply: bool, days: int) -> int:
    if AsyncSessionLocal is None:
        print("DATABASE_URL이 비어 있습니다 — 더미 모드에서는 돌릴 수 없습니다.")
        return EXIT_NO_DATABASE

    collector = WikimediaPageviewCollector()
    yesterday = date.today() - timedelta(days=1)
    totals: list[tuple[int, str]] = []
    written = failed = 0
    async with AsyncSessionLocal() as session:
        repository = WikiPageviewPgRepository(session)
        names = await repository.list_wrestler_names()
        choice = await choose_titles(names, get_wiki_title_port())
        if choice is None:
            print("위키 제목 해석에 실패했습니다 — 아무것도 받지 않았습니다.")
            return EXIT_TITLES_FAILED
        print(
            f"선수 {len(names)}명 · 문서 고름 {len(choice.chosen)} · 건너뜀 {len(choice.skipped)}"
        )
        for name, reason in sorted(choice.skipped.items()):
            print(f"  건너뜀  {name:<28} {reason}")

        for name, article in sorted(choice.chosen.items()):
            latest = await repository.latest_day(article)
            start = (
                latest + timedelta(days=1)
                if latest
                else yesterday - timedelta(days=days - 1)
            )
            if start > yesterday:
                continue
            views = await collector.daily(article, start, yesterday)
            await asyncio.sleep(PAUSE_SECONDS)
            if views is None:
                failed += 1
                print(f"  실패    {name:<28} {article}")
                continue
            last_week = sum(
                v for d, v in views.items() if d > yesterday - timedelta(days=7)
            )
            totals.append((last_week, name))
            if apply:
                written += await repository.upsert(name, article, views)
            else:
                written += len(views)
        if apply:
            await session.commit()
        else:
            await session.rollback()

    print(f"\n최근 7일 조회수 상위 10 (어제 {yesterday} 기준):")
    for views, name in sorted(totals, reverse=True)[:10]:
        print(f"  {name:<28} {views:>8,}")
    verb = "반영 완료" if apply else "드라이런 — 쓸 예정"
    print(f"\n{verb}: {written}행 · 실패 {failed}개 문서")
    if not apply:
        print("아무것도 쓰지 않았습니다. 쓰려면 --apply")
    return 0


def _parse(argv: list[str]) -> tuple[bool, int] | None:
    apply, days = False, DEFAULT_DAYS
    rest = list(argv)
    while rest:
        arg = rest.pop(0)
        if arg == "--apply":
            apply = True
        elif arg == "--days" and rest and rest[0].isdigit():
            days = int(rest.pop(0))
        else:
            return None
    return (apply, days) if days > 0 else None


if __name__ == "__main__":
    parsed = _parse(sys.argv[1:])
    if parsed is None:
        print("사용법: collect_wrestler_pageviews.py [--days 90] [--apply]")
        sys.exit(EXIT_USAGE)
    sys.exit(asyncio.run(main(apply=parsed[0], days=parsed[1])))
