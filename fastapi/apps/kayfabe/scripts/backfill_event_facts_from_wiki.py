"""끝난 대회의 **관중 수와 경기 시간**을 위키 대회 문서에서 채운다.

읽는 곳은 결과 확정과 같은 문서다(`wiki_event_titles`) — 정보 상자의 `attendance`,
결과 표의 `timeN`. 경기 짝짓기도 결과 확정의 `pair_results`를 그대로 쓴다.

- 모델을 부르지 않는다. 코퍼스에 아무것도 넣지 않는다.
- 바뀐 값만 쓴다(멱등). 위키가 비운 칸으로 기존 값을 지우지 않는다.
- 평점(Observer 별점)은 읽지 않는다 — 경기와 확실히 짝지을 수 없다(`wiki_event_facts`).

실행 — **기본이 드라이런이고, 쓰려면 `--apply`:**

    cd fastapi
    PYTHONUTF8=1 PYTHONPATH=apps:. uv run python \\
        apps/kayfabe/scripts/backfill_event_facts_from_wiki.py [--event summerslam] [--apply]

결과 확정(`verify_match_results.py`) **뒤에** 돌린다 — 승자가 있어야 짝을 짓는다.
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
from kayfabe.adapter.outbound.pg.event_facts_pg_repository import (  # noqa: E402
    EventFactsPgRepository,
)
from kayfabe.app.ports.output.event_facts_repository import (  # noqa: E402
    EventFactsChange,
)
from kayfabe.app.services.wiki_event_facts import (  # noqa: E402
    WikiEventFactsLookup,
    changes_for,
)
from ontology.dependencies.wiki_article_provider import (  # noqa: E402
    get_wiki_article_port,
)

EXIT_USAGE = 2
EXIT_NO_DATABASE = 4


def _clock(seconds: int) -> str:
    minutes, sec = divmod(seconds, 60)
    return f"{minutes}:{sec:02d}"


async def main(*, apply: bool, event_slug: str | None) -> int:
    if AsyncSessionLocal is None:
        print("DATABASE_URL이 비어 있습니다 — 더미 모드에서는 돌릴 수 없습니다.")
        return EXIT_NO_DATABASE

    lookup = WikiEventFactsLookup(get_wiki_article_port())
    written_events = written_matches = 0
    async with AsyncSessionLocal() as session:
        repository = EventFactsPgRepository(session)
        targets = await repository.list_finished(event_slug)
        print(f"끝난 대회 {len(targets)}개")
        for target in targets:
            facts = await lookup.find(target.slug, target.candidates)
            if facts is None:
                print(f"  {target.slug:<28} 문서 모름 — 건너뜀")
                continue
            attendance, durations = changes_for(
                target.attendance, target.durations, facts
            )
            print(
                f"  {target.slug:<28} 관중 {facts.attendance or '-':>7} "
                f"· 시간 {len(facts.durations)}/{len(target.candidates)}경기 "
                f"· 짝 못 지음 {facts.unpaired} "
                f"· 새로 쓸 것: 관중 {'예' if attendance else '아니오'}, 시간 {len(durations)}"
            )
            for key, seconds in durations.items():
                print(f"      {key:<26} {_clock(seconds)}")
            if attendance is None and not durations:
                continue
            written_events += 1 if attendance is not None else 0
            written_matches += len(durations)
            if apply:
                await repository.save(
                    EventFactsChange(
                        slug=target.slug, attendance=attendance, durations=durations
                    )
                )
        if apply:
            await session.commit()
        else:
            await session.rollback()

    verb = "반영 완료" if apply else "드라이런 — 쓸 예정"
    print(f"\n{verb}: 관중 {written_events}개 대회 · 경기 시간 {written_matches}건")
    if not apply:
        print("아무것도 쓰지 않았습니다. 쓰려면 --apply")
    return 0


def _parse(argv: list[str]) -> tuple[bool, str | None] | None:
    apply = False
    event_slug: str | None = None
    rest = list(argv)
    while rest:
        arg = rest.pop(0)
        if arg == "--apply":
            apply = True
        elif arg == "--event" and rest:
            event_slug = rest.pop(0)
        else:
            return None
    return apply, event_slug


if __name__ == "__main__":
    parsed = _parse(sys.argv[1:])
    if parsed is None:
        print("사용법: backfill_event_facts_from_wiki.py [--event SLUG] [--apply]")
        sys.exit(EXIT_USAGE)
    sys.exit(asyncio.run(main(apply=parsed[0], event_slug=parsed[1])))
