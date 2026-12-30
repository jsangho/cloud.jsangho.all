"""PLE 대회마다 영어 위키백과 **첫머리 요약**을 `event_wiki_profiles`에 모은다.

1. `ple_events.slug`를 위키 회차 문서로 바꾼다 — 결과 확정·관중 수집과 같은 표
   (`wiki_event_titles.article_title_for`). 표에 없는 대회는 건너뛴다(지어내지 않는다).
2. 문서의 0번 절 하나를 읽는다(`action=parse` · 개정본 id가 같은 응답에 온다).
   첫머리 문단을 평문으로 뽑는다(선수판과 같은 `lead_plain_text`).
3. 첫머리 글이 지난번과 같고 요약이 있으면 요약을 그대로 둔다. 아니면 Groq로 3~4문장
   한국어 요약을 만든다(`--no-summary`면 만들지 않는다 — 원문이 바뀐 행은 요약이 빈다).
4. 대회 슬러그로 덮어쓴다(멱등).

위키는 연속 요청에 429를 준다 — 문서 사이를 1.5초 띄운다. Groq 무료 등급은 분당
8,000토큰이라 요약을 만든 뒤에는 더 쉰다. 선수판(`collect_wrestler_wiki_profiles.py`)과
같은 간격이다.

    cd fastapi
    PYTHONUTF8=1 PYTHONPATH=apps:. uv run python \\
        apps/kayfabe/scripts/collect_event_wiki_profiles.py \\
        [--only wrestlemania]... [--no-summary] [--dry-run]

`--dry-run`은 무엇을 쓸지 보여 주기만 한다. `--only`와 함께면 **DB를 아예 열지 않는다**
(이전 행과 비교하지 않으므로 요약 상태는 `off`/`new`로만 나온다).
"""

from __future__ import annotations

import sys
from pathlib import Path

_APPS_DIR = Path(__file__).resolve().parents[2]
if str(_APPS_DIR) not in sys.path:
    sys.path.insert(0, str(_APPS_DIR))

import asyncio  # noqa: E402
from dataclasses import dataclass, field  # noqa: E402

import kayfabe.adapter.inbound.api.v1.ple_events_router  # noqa: F401,E402
from core.matrix.grid_oracle_database_manager import AsyncSessionLocal  # noqa: E402
from kayfabe.adapter.outbound.pg.event_wiki_profile_pg_repository import (  # noqa: E402
    EventWikiProfilePgRepository,
)
from kayfabe.adapter.outbound.translation.llm_event_wiki_summarizer import (  # noqa: E402
    LlmEventWikiSummarizer,
)
from kayfabe.app.services.event_wiki_profile_collector import (  # noqa: E402
    EventProfileOutcome,
    EventWikiProfileCollector,
)
from kayfabe.app.services.wiki_event_titles import article_title_for  # noqa: E402
from ontology.adapter.outbound.groq_generator import DEFAULT_GROQ_MODEL  # noqa: E402
from ontology.dependencies.groq_generation_provider import (  # noqa: E402
    get_groq_generation_use_case,
)
from ontology.dependencies.wiki_article_provider import (  # noqa: E402
    get_wiki_article_port,
)

EXIT_USAGE = 2
EXIT_NO_DATABASE = 4
EXIT_NO_GROQ = 6
#: 문서 사이 간격(초). 선수판과 같다(2026-12-28 연속 요청에 429).
PAUSE_SECONDS = 1.5
#: 요약을 새로 만든 뒤 더 쉬는 시간(초) — 분당 8천 토큰 한도.
SUMMARY_PAUSE_SECONDS = 15.0


@dataclass(frozen=True)
class Options:
    only: tuple[str, ...] = ()
    dry_run: bool = False
    summary: bool = True
    #: 요약 모델. Groq 일일 요청 한도(100)가 **모델마다 따로**라 바꿔 돌릴 수 있게 둔다
    #: (2026-12-30 — 120b 한도를 뉴스 번역에 남기려고 20b 로 돌렸다).
    model: str = DEFAULT_GROQ_MODEL


@dataclass
class Tally:
    written: int = 0
    unknown: list[str] = field(default_factory=list)
    failed: list[str] = field(default_factory=list)
    summaries: dict[str, int] = field(default_factory=dict)


async def main(options: Options) -> int:
    summarizer = None
    if options.summary:
        generator = get_groq_generation_use_case()
        if generator is None:
            print("GROQ_API_KEY가 없습니다 — 요약 없이 돌리려면 --no-summary")
            return EXIT_NO_GROQ
        summarizer = LlmEventWikiSummarizer(generator, model=options.model)
    collector = EventWikiProfileCollector(
        articles=get_wiki_article_port(), summarizer=summarizer
    )

    if options.dry_run and options.only:
        # 슬러그가 주어진 드라이런은 DB를 열지 않는다 — 읽기조차 하지 않는다.
        return await _run(collector, None, list(options.only), options)
    if AsyncSessionLocal is None:
        print(
            "DATABASE_URL이 비어 있습니다 — DB 없이는 --dry-run --only 로만 돌 수 있습니다."
        )
        return EXIT_NO_DATABASE

    async with AsyncSessionLocal() as session:
        repository = EventWikiProfilePgRepository(session)
        slugs = list(options.only) or await repository.list_event_slugs()
        code = await _run(collector, repository, slugs, options)
        if options.dry_run or code != 0:
            await session.rollback()
        else:
            await session.commit()
    return code


async def _run(
    collector: EventWikiProfileCollector,
    repository: EventWikiProfilePgRepository | None,
    slugs: list[str],
    options: Options,
) -> int:
    tally = Tally()
    print(f"대회 {len(slugs)}개")
    for slug in slugs:
        title = article_title_for(slug)
        if title is None:
            tally.unknown.append(slug)
            print(f"  건너뜀  {slug:<28} 문서 모름(wiki_event_titles 표에 없음)")
            continue
        previous = await repository.find(slug) if repository else None
        outcome = await collector.collect(slug, title, previous=previous)
        await asyncio.sleep(PAUSE_SECONDS)
        _report(outcome, tally, verbose=options.dry_run)
        if outcome.profile is None:
            continue
        if outcome.summary_status == "new":
            await asyncio.sleep(SUMMARY_PAUSE_SECONDS)
        if repository is not None and not options.dry_run:
            await repository.upsert(outcome.profile)
        tally.written += 1

    print()
    for label, which in (("문서 모름", tally.unknown), ("조회 실패", tally.failed)):
        if which:
            print(f"{label} {len(which)}개: {', '.join(which)}")
    print("요약:", ", ".join(f"{k} {v}" for k, v in sorted(tally.summaries.items())))
    verb = "드라이런 — 쓸 예정" if options.dry_run else "반영 완료"
    print(
        f"{verb}: {tally.written}개 · 문서 모름 {len(tally.unknown)}개 "
        f"· 실패 {len(tally.failed)}개"
    )
    return 0


def _report(outcome: EventProfileOutcome, tally: Tally, *, verbose: bool) -> None:
    profile = outcome.profile
    if profile is None:
        tally.failed.append(f"{outcome.slug}({outcome.problem})")
        print(f"  실패    {outcome.slug:<28} {outcome.problem}")
        return
    tally.summaries[outcome.summary_status] = (
        tally.summaries.get(outcome.summary_status, 0) + 1
    )
    print(
        f"  ✓ {outcome.slug:<28} {profile.article_title} @{profile.revision_id} "
        f"· 첫머리 {len(profile.lead_text)}자 · 요약 {outcome.summary_status}"
    )
    if verbose:
        print(f"      url        {profile.article_url}")
        print(f"      sha256     {profile.lead_hash[:12]}")
        print(f"      lead[:300] {profile.lead_text[:300]}")
        if profile.summary_ko:
            print(f"      summaryKo  {profile.summary_ko}")


def _parse(argv: list[str]) -> Options | None:
    only: list[str] = []
    dry_run, summary = False, True
    model = DEFAULT_GROQ_MODEL
    rest = list(argv)
    while rest:
        arg = rest.pop(0)
        if arg == "--dry-run":
            dry_run = True
        elif arg == "--no-summary":
            summary = False
        elif arg == "--model" and rest and rest[0].strip():
            model = rest.pop(0).strip()
        elif arg == "--only" and rest and rest[0].strip():
            only.append(rest.pop(0).strip())
        else:
            return None
    return Options(only=tuple(only), dry_run=dry_run, summary=summary, model=model)


if __name__ == "__main__":
    parsed = _parse(sys.argv[1:])
    if parsed is None:
        print(
            "사용법: collect_event_wiki_profiles.py [--only SLUG]... "
            "[--no-summary] [--dry-run] [--model 모델]"
        )
        sys.exit(EXIT_USAGE)
    sys.exit(asyncio.run(main(parsed)))
