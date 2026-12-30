"""다가오는 대회의 보도 기사를 예측 코퍼스에 미리 넣는다 (2026-12-30).

헤드라인 표(`wrestling_headlines` · 6시간마다 RSS로 쌓인다)에서 다가오는 대회의 참가자나
대회 이름을 언급한 뉴스를 골라, 지식 적재 유스케이스로 본문을 받아 넣는다. 고르는 규칙은
`domain/services/pre_event_press.py` 에 있다.

**`kayfabe-fill-predictions.service` 가 예측보다 먼저 부른다** — 같은 날 생성이 그
기사를 읽을 수 있게. 대회 전에 수집한 기사만 근거가 된다.

기본이 드라이런이다:

    cd /app/fastapi && PYTHONUTF8=1 PYTHONPATH=apps:. python \\
        apps/kayfabe/scripts/collect_pre_event_press.py
    ... --apply            # 실제로 넣는다
    ... --limit 5          # 하루 상한 (기본 10)

종료 코드: 0 정상(넣을 것이 없었던 경우 포함) · 1 넣으려 했는데 하나도 못 받음 · 2 사용법
"""

from __future__ import annotations

import sys
from pathlib import Path

_APPS_DIR = Path(__file__).resolve().parents[2]
if str(_APPS_DIR) not in sys.path:
    sys.path.insert(0, str(_APPS_DIR))

import asyncio  # noqa: E402
from datetime import UTC, datetime  # noqa: E402
from urllib.parse import urlparse  # noqa: E402

from sqlalchemy import text  # noqa: E402

from core.matrix.grid_oracle_database_manager import AsyncSessionLocal  # noqa: E402
from kayfabe.app.dtos.knowledge_ingestion_dto import (  # noqa: E402
    IngestKnowledgeCommand,
)
from kayfabe.app.services.prediction_knowledge_sources import (  # noqa: E402
    ALLOWED_DOMAINS,
)
from kayfabe.dependencies.knowledge_ingestion_provider import (  # noqa: E402
    get_knowledge_ingestion_use_case,
)
from kayfabe.domain.services.pre_event_press import (  # noqa: E402
    DEFAULT_DAILY_LIMIT,
    PressHeadline,
    UpcomingEvent,
    select_pre_event_press,
)
from kayfabe.scripts.ingest_event_knowledge import (  # noqa: E402
    _competitor_names,
)
from kayfabe.scripts.ingest_prediction_knowledge import (  # noqa: E402
    DEFAULT_MAX_CHUNKS,
)

EXIT_NOTHING_COLLECTED = 1
EXIT_USAGE = 2


async def _load() -> tuple[list[UpcomingEvent], list[PressHeadline], frozenset[str]]:
    async with AsyncSessionLocal() as session:
        event_rows = (
            await session.execute(
                text(
                    "select e.slug, e.label, e.start_date, "
                    "array_remove(array_agg(m.card_json), null) "
                    "from ple_events e left join ple_matches m on m.event_id = e.id "
                    "where e.status = 'upcoming' group by e.id"
                )
            )
        ).all()
        headline_rows = (
            await session.execute(
                text(
                    "select url, title, category, published_at, body_names "
                    "from wrestling_headlines where category = 'news'"
                )
            )
        ).all()
        ingested = (
            await session.execute(
                text("select distinct source_url from ple_knowledge_chunks")
            )
        ).scalars()
        ingested_urls = frozenset(ingested)

    events = []
    for slug, label, start_date, cards in event_rows:
        names: list[str] = []
        for card_json in cards or []:
            for name in _competitor_names(card_json):
                if name not in names:
                    names.append(name)
        events.append(UpcomingEvent(slug, label, start_date, tuple(names)))
    headlines = [
        PressHeadline(url, title, category, published_at, tuple(body or ()))
        for url, title, category, published_at, body in headline_rows
        if urlparse(url).hostname in ALLOWED_DOMAINS
    ]
    return events, headlines, ingested_urls


async def main(*, apply: bool, limit: int) -> int:
    events, headlines, ingested = await _load()
    today = datetime.now(UTC).date()
    picks = select_pre_event_press(
        headlines, events, today=today, already_ingested=ingested, limit=limit
    )
    open_events = [e.slug for e in events if e.start_date and e.start_date > today]
    print(
        f"다가오는 대회 {len(open_events)} · 뉴스 헤드라인 {len(headlines)} · 고른 기사 {len(picks)}"
    )
    for pick in picks:
        print(
            f"  {pick.event_slug:24} {', '.join(pick.matched)[:40]:40} {pick.title[:70]}"
        )
    if not picks:
        print("넣을 기사가 없다 — 할 일 없음")
        return 0
    if not apply:
        print("드라이런 — 넣으려면 --apply")
        return 0

    async with AsyncSessionLocal() as session:
        use_case = get_knowledge_ingestion_use_case(
            session, max_chunks=DEFAULT_MAX_CHUNKS
        )
        summary = await use_case.ingest(
            IngestKnowledgeCommand(urls=tuple(p.url for p in picks))
        )
        await session.commit()
    print(
        f"요청 {summary.requested} · 수집 {summary.collected} · 저장 {summary.stored} "
        f"· 중복 {summary.duplicates} · 실패 {summary.failed} "
        f"· 계보없음 {summary.provenance_unavailable}"
    )
    return 0 if summary.collected else EXIT_NOTHING_COLLECTED


def _parse(argv: list[str]) -> tuple[bool, int] | None:
    apply, limit = False, DEFAULT_DAILY_LIMIT
    rest = list(argv)
    while rest:
        arg = rest.pop(0)
        if arg == "--apply":
            apply = True
        elif arg == "--limit" and rest and rest[0].isdigit():
            limit = int(rest.pop(0))
        else:
            return None
    return apply, limit


if __name__ == "__main__":
    parsed = _parse(sys.argv[1:])
    if parsed is None:
        print("사용법: collect_pre_event_press.py [--apply] [--limit N]")
        raise SystemExit(EXIT_USAGE)
    raise SystemExit(asyncio.run(main(apply=parsed[0], limit=parsed[1])))
