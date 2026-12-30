"""선수마다 영어 위키백과 **프로필**을 `wrestler_wiki_profiles`에 모은다.

1. `wrestlers.name`을 위키 정규 문서로 바꾼다 — 조회수 수집과 같은 규칙
   (`wrestler_wiki_titles.choose_titles` · `(wrestler)` 우선 · 고정표).
2. 문서의 0번 절 하나를 읽는다(`action=parse` · 개정본 id가 같은 응답에 온다).
   정보 상자에서 링네임·데뷔·은퇴를, 첫머리 문단을 평문으로 뽑는다
   (`wrestler_wiki_profile_parser` — 깔끔히 안 읽히는 칸은 비운다).
3. 첫머리 글이 지난번과 같고 요약이 있으면 요약을 그대로 둔다. 아니면 Groq로 3~4문장
   한국어 요약을 만든다(`--no-summary`면 만들지 않는다 — 원문이 바뀐 행은 요약이 빈다).
4. 선수 이름으로 덮어쓴다(멱등).

위키는 연속 요청에 429를 준다 — 문서 사이를 1.5초 띄운다. Groq 무료 등급은 분당
8,000토큰이라 요약을 만든 뒤에는 더 쉰다.

    cd fastapi
    PYTHONUTF8=1 PYTHONPATH=apps:. uv run python \\
        apps/kayfabe/scripts/collect_wrestler_wiki_profiles.py \\
        [--only "Roman Reigns"]... [--no-summary] [--dry-run]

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
from kayfabe.adapter.outbound.pg.wrestler_wiki_profile_pg_repository import (  # noqa: E402
    WrestlerWikiProfilePgRepository,
)
from kayfabe.adapter.outbound.translation.llm_wrestler_wiki_summarizer import (  # noqa: E402
    LlmWrestlerWikiSummarizer,
)
from kayfabe.app.services.wrestler_wiki_profile_collector import (  # noqa: E402
    ProfileOutcome,
    WrestlerWikiProfileCollector,
)
from kayfabe.app.services.wrestler_wiki_titles import choose_titles  # noqa: E402
from ontology.adapter.outbound.groq_generator import DEFAULT_GROQ_MODEL  # noqa: E402
from ontology.dependencies.groq_generation_provider import (  # noqa: E402
    get_groq_generation_use_case,
)
from ontology.dependencies.wiki_article_provider import (  # noqa: E402
    get_wiki_article_port,
)
from ontology.dependencies.wiki_title_provider import get_wiki_title_port  # noqa: E402

EXIT_USAGE = 2
EXIT_NO_DATABASE = 4
EXIT_TITLES_FAILED = 5
EXIT_NO_GROQ = 6
#: 문서 사이 간격(초). 2026-12-28 조사 중 연속 요청에 429를 받았다.
PAUSE_SECONDS = 1.5
#: 요약을 새로 만든 뒤 더 쉬는 시간(초) — 한 번에 약 2천 토큰, 분당 8천 토큰 한도.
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
    failed: list[str] = field(default_factory=list)
    no_infobox: list[str] = field(default_factory=list)
    empty_fields: dict[str, list[str]] = field(default_factory=dict)
    summaries: dict[str, int] = field(default_factory=dict)


async def main(options: Options) -> int:
    summarizer = None
    if options.summary:
        generator = get_groq_generation_use_case()
        if generator is None:
            print("GROQ_API_KEY가 없습니다 — 요약 없이 돌리려면 --no-summary")
            return EXIT_NO_GROQ
        summarizer = LlmWrestlerWikiSummarizer(generator, model=options.model)
    collector = WrestlerWikiProfileCollector(
        articles=get_wiki_article_port(), summarizer=summarizer
    )

    if options.dry_run and options.only:
        # 이름이 주어진 드라이런은 DB를 열지 않는다 — 읽기조차 하지 않는다.
        return await _run(collector, None, list(options.only), options)
    if AsyncSessionLocal is None:
        print(
            "DATABASE_URL이 비어 있습니다 — DB 없이는 --dry-run --only 로만 돌 수 있습니다."
        )
        return EXIT_NO_DATABASE

    async with AsyncSessionLocal() as session:
        repository = WrestlerWikiProfilePgRepository(session)
        names = list(options.only) or await repository.list_wrestler_names()
        code = await _run(collector, repository, names, options)
        if options.dry_run or code != 0:
            await session.rollback()
        else:
            await session.commit()
    return code


async def _run(
    collector: WrestlerWikiProfileCollector,
    repository: WrestlerWikiProfilePgRepository | None,
    names: list[str],
    options: Options,
) -> int:
    choice = await choose_titles(names, get_wiki_title_port())
    if choice is None:
        print("위키 제목 해석에 실패했습니다 — 아무것도 받지 않았습니다.")
        return EXIT_TITLES_FAILED
    print(
        f"선수 {len(names)}명 · 문서 고름 {len(choice.chosen)} · 건너뜀 {len(choice.skipped)}"
    )
    for name, reason in sorted(choice.skipped.items()):
        print(f"  건너뜀  {name:<28} {reason}")

    tally = Tally()
    for name, title in sorted(choice.chosen.items()):
        previous = await repository.find(name) if repository else None
        outcome = await collector.collect(name, title, previous=previous)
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
    for label, who in (
        ("조회 실패", tally.failed),
        ("선수 정보 상자 없음", tally.no_infobox),
        *((f"비어 있는 칸 {k}", v) for k, v in sorted(tally.empty_fields.items())),
    ):
        if who:
            print(f"{label} {len(who)}명: {', '.join(who)}")
    print("요약:", ", ".join(f"{k} {v}" for k, v in sorted(tally.summaries.items())))
    verb = "드라이런 — 쓸 예정" if options.dry_run else "반영 완료"
    print(f"{verb}: {tally.written}명 · 실패 {len(tally.failed)}명")
    return 0


def _report(outcome: ProfileOutcome, tally: Tally, *, verbose: bool) -> None:
    profile = outcome.profile
    if profile is None:
        tally.failed.append(f"{outcome.name}({outcome.problem})")
        print(f"  실패    {outcome.name:<28} {outcome.problem}")
        return
    tally.summaries[outcome.summary_status] = (
        tally.summaries.get(outcome.summary_status, 0) + 1
    )
    if not outcome.has_infobox:
        tally.no_infobox.append(outcome.name)
    else:
        for key, empty in (
            ("ring_names", not profile.ring_names),
            ("debut", profile.debut is None),
        ):
            if empty:
                tally.empty_fields.setdefault(key, []).append(outcome.name)
    print(
        f"  ✓ {outcome.name:<28} {profile.article_title} @{profile.revision_id} "
        f"· 링네임 {len(profile.ring_names)} · 데뷔 {profile.debut} · 은퇴 {profile.retired} "
        f"· 요약 {outcome.summary_status}"
    )
    if verbose:
        print(f"      url        {profile.article_url}")
        print(f"      ringNames  {list(profile.ring_names)}")
        print(
            f"      lead       {len(profile.lead_text)}자 · sha256 {profile.lead_hash[:12]}"
        )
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
            '사용법: collect_wrestler_wiki_profiles.py [--only "이름"]... '
            "[--no-summary] [--dry-run] [--model 모델]"
        )
        sys.exit(EXIT_USAGE)
    sys.exit(asyncio.run(main(parsed)))
