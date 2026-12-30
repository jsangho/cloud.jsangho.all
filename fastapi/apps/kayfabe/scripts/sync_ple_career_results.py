"""역대 PLE 결과표를 위키에서 읽어 `ple_career_results`에 넣는다 — 선수 통산·연도별 전적.

읽는 곳: `List of WWE pay-per-view and livestreaming supercards`의 지난 대회 → 대회
문서마다 `{{Pro wrestling results table}}`. 모델을 부르지 않는다. 대회 단위로 통째
교체하므로 다시 돌려도 같은 결과다(멱등).

실행 — **기본이 드라이런이고, 쓰려면 `--apply`:**

    cd fastapi
    PYTHONUTF8=1 PYTHONPATH=apps:. uv run python \\
        apps/kayfabe/scripts/sync_ple_career_results.py \\
        [--year 2026] [--event "WrestleMania XL"] [--missing-only] [--apply]

- 처음 한 번은 전체(대회 약 540개 · 요청 약 1,600번 · 1초 간격이라 30분 남짓).
- 그 뒤로는 대회가 끝날 때마다 `--year <올해>`면 된다.
- `--missing-only`는 아직 행이 없는 대회만 — 끊긴 전체 실행을 이어 갈 때 쓴다.
- `--daily`는 **올해 대회 전부 + 아직 행이 없는 대회**다. 매일 타이머가 이것을 돈다
  (`deploy/systemd/kayfabe-sync-champions.service`). 올해 대회를 다시 읽는 것은 위키
  결과가 대회 뒤 며칠간 고쳐지기 때문이고, 없는 대회를 줍는 것은 12월 말 대회가 해를
  넘겨 빠지지 않게 하려는 것이다.
"""

from __future__ import annotations

import sys
from pathlib import Path

_APPS_DIR = Path(__file__).resolve().parents[2]
if str(_APPS_DIR) not in sys.path:
    sys.path.insert(0, str(_APPS_DIR))

import argparse  # noqa: E402
import asyncio  # noqa: E402
from collections import Counter  # noqa: E402
from datetime import date  # noqa: E402

import kayfabe.adapter.inbound.api.v1.ple_events_router  # noqa: F401,E402
from core.matrix.grid_oracle_database_manager import AsyncSessionLocal  # noqa: E402
from kayfabe.adapter.outbound.pg.ple_career_result_pg_repository import (  # noqa: E402
    PleCareerResultPgRepository,
)
from kayfabe.app.services.ple_career_collector import (  # noqa: E402
    NOT_WWE,
    EventResults,
    PleCareerCollector,
)
from ontology.dependencies.wiki_article_provider import (  # noqa: E402
    get_wiki_article_port,
)
from ontology.dependencies.wiki_title_provider import (  # noqa: E402
    get_wiki_title_port,
)

EXIT_NO_DATABASE = 4
EXIT_NO_LIST = 5
#: 위키는 연속 요청에 429를 준다 — 대회 사이에 쉰다.
PAUSE_SECONDS = 1.0


async def main(args: argparse.Namespace) -> int:
    collector = PleCareerCollector(
        articles=get_wiki_article_port(), titles=get_wiki_title_port()
    )
    events = await collector.list_events()
    if not events:
        print("대회 목록을 읽지 못했습니다.")
        return EXIT_NO_LIST
    if args.year:
        events = [e for e in events if e.year == args.year]
    if args.event:
        events = [e for e in events if e.title == args.event]

    if args.apply and AsyncSessionLocal is None:
        print("DATABASE_URL이 비어 있습니다 — --apply는 DB가 있어야 합니다.")
        return EXIT_NO_DATABASE

    stored: set[str] = set()
    if (args.missing_only or args.daily) and AsyncSessionLocal is not None:
        async with AsyncSessionLocal() as session:
            stored = await PleCareerResultPgRepository(session).stored_events()
    if args.missing_only:
        events = [e for e in events if e.title not in stored]
    if args.daily:
        this_year = date.today().year
        events = [e for e in events if e.year == this_year or e.title not in stored]

    print(f"대상 대회 {len(events)}개")
    problems: Counter[str] = Counter()
    written = 0
    for i, event in enumerate(events, start=1):
        result = await collector.collect(event)
        if isinstance(result, str):
            problems[result] += 1
            print(f"  [{i}/{len(events)}] {event.year} {event.title} — {result}")
            if result == NOT_WWE and args.apply:
                # 예전에 넣은 행이 있으면 지운다 — 빈 목록으로 교체.
                async with AsyncSessionLocal() as session:
                    await PleCareerResultPgRepository(session).replace_event(
                        event.title, event.year, None, []
                    )
                    await session.commit()
        else:
            written += len(result.rows)
            _report(i, len(events), result, verbose=args.verbose)
            if args.apply:
                async with AsyncSessionLocal() as session:
                    await PleCareerResultPgRepository(session).replace_event(
                        event.title, event.year, result.revision_id, result.rows
                    )
                    await session.commit()
        await asyncio.sleep(PAUSE_SECONDS)

    verb = "반영 완료" if args.apply else "드라이런 — 쓸 예정"
    print(f"\n{verb}: {written}행 · 실패 {sum(problems.values())}개 {dict(problems)}")
    if not args.apply:
        print("아무것도 쓰지 않았습니다. 쓰려면 --apply")
    return 0


def _report(i: int, n: int, result: EventResults, *, verbose: bool) -> None:
    print(
        f"  [{i}/{n}] {result.event.year} {result.event.title} — "
        f"경기 {len(result.matches)} · 행 {len(result.rows)}"
    )
    if verbose:
        for m in result.matches:
            if m.drawn:
                print(f"      {m.key:<6} 무: {', '.join(m.drawn)}")
            else:
                print(
                    f"      {m.key:<6} {', '.join(m.winners)}  >  {', '.join(m.losers)}"
                )


def _parse(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--year", type=int)
    parser.add_argument("--event")
    parser.add_argument("--missing-only", action="store_true")
    parser.add_argument("--daily", action="store_true")
    parser.add_argument("--verbose", action="store_true")
    parser.add_argument("--apply", action="store_true")
    return parser.parse_args(argv)


if __name__ == "__main__":
    sys.exit(asyncio.run(main(_parse(sys.argv[1:]))))
