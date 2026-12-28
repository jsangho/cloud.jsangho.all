"""레슬링 매체 RSS 헤드라인을 `wrestling_headlines`에 쌓고 한국어로 옮긴다.

1. 허용 매체 피드를 받는다(`headline_feed_collector.FEEDS`).
2. 제목을 분류한다 — 위클리 리포트 · PLE 리포트 · 뉴스 · 숨김(`headline_classifier`).
   본문(RSS 요약)에서 명부 이름을 찾아 `body_names` 로 남긴다 — 본문 글은 버린다.
3. 처음 보는 링크만 넣는다. 이미 있는데 `body_names` 가 빈(칸이 생기기 전) 행은 채운다.
4. 화면에 낼 제목 중 번역이 없는 것을 묶어서 옮긴다(Groq). 사람 이름은 명부의 한글
   표기를 용어집으로 준다. 실패한 것은 다음 번에 다시.

피드가 이틀~닷새치뿐이라 서버 크론이 여섯 시간마다 돌린다. 몇 번 돌려도 같다.
기본은 드라이런이고 `--apply`여야 쓴다.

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
import collections  # noqa: E402
from dataclasses import replace  # noqa: E402

import kayfabe.adapter.inbound.api.v1.ple_events_router  # noqa: F401,E402
from core.matrix.grid_oracle_database_manager import AsyncSessionLocal  # noqa: E402
from kayfabe.adapter.outbound.collectors.headline_feed_collector import (  # noqa: E402
    FEEDS,
    HeadlineFeedCollector,
)
from kayfabe.adapter.outbound.pg.wrestling_headline_pg_repository import (  # noqa: E402
    WrestlingHeadlinePgRepository,
)
from kayfabe.adapter.outbound.translation.llm_headline_translator import (  # noqa: E402
    LlmHeadlineTranslator,
)
from kayfabe.domain.services.headline_classifier import classify  # noqa: E402
from kayfabe.domain.services.headline_glossary import glossary_for  # noqa: E402
from kayfabe.domain.services.riser_reasons import names_in_text  # noqa: E402
from ontology.dependencies.groq_generation_provider import (  # noqa: E402
    get_groq_generation_use_case,
)

EXIT_NO_DATABASE = 4
EXIT_ALL_FEEDS_FAILED = 5
#: 한 번에 옮길 제목 수 — 응답 JSON이 길어지면 길이가 어긋날 확률이 오른다.
BATCH = 10
#: 한 번 돌 때 옮길 최대 수(밀린 것이 많아도 호출 수를 묶는다).
MAX_PER_RUN = 120
#: 묶음 사이 쉬는 시간 — Groq 무료 등급은 분당 8,000토큰이고 묶음 하나가 2~3천을 쓴다.
PAUSE_SECONDS = 20.0


async def main(*, apply: bool) -> int:
    headlines, failed = await HeadlineFeedCollector().fetch_all()
    print(
        f"피드 {len(FEEDS) - len(failed)}/{len(FEEDS)}곳 · 헤드라인 {len(headlines)}건"
    )
    for url in failed:
        print(f"  실패: {url}")
    if len(failed) == len(FEEDS):
        return EXIT_ALL_FEEDS_FAILED
    if AsyncSessionLocal is None:
        print("DATABASE_URL이 비어 있습니다 — 더미 모드에서는 돌릴 수 없습니다.")
        return EXIT_NO_DATABASE

    async with AsyncSessionLocal() as session:
        repository = WrestlingHeadlinePgRepository(session)
        known = await repository.known_names()
        names = list(known)
        classified = []
        for h in headlines:
            kind = classify(h.title, names)
            # 본문 글은 여기서 버린다 — 표에는 거기서 찾은 이름만 간다.
            h = replace(h, body_names=names_in_text(names, h.summary), summary=None)
            classified.append(
                replace(h, category=kind.category, show=kind.show) if kind else h
            )
        counts = collections.Counter(h.category or "숨김" for h in classified)
        print("분류: " + " · ".join(f"{k} {v}" for k, v in counts.most_common()))
        with_body = sum(1 for h in classified if h.body_names)
        print(f"본문에 명부 이름이 나온 기사 {with_body}건")
        if not apply:
            print("드라이런 — 쓰지 않았습니다(--apply).")
            return 0

        added = await repository.add_new(classified)
        print(f"새 헤드라인 {added}건")
        filled = await repository.fill_body_names(classified)
        print(f"본문 이름 채움(기존 행) {filled}건")

        generator = get_groq_generation_use_case()
        if generator is None:
            print("GROQ_API_KEY가 없습니다 — 번역은 건너뜁니다(원문으로 보입니다).")
        else:
            translator = LlmHeadlineTranslator(generator)
            pending = await repository.pending_translations(MAX_PER_RUN)
            done = 0
            for i in range(0, len(pending), BATCH):
                batch = pending[i : i + BATCH]
                titles = [title for _, title in batch]
                # 그 묶음 제목에 나오는 이름·지명만 넣는다 — 230명을 다 싣지 않는다.
                glossary = glossary_for(titles, known)
                result = await translator.translate(titles, glossary=glossary)
                saved = {
                    hid: ko for (hid, _), ko in zip(batch, result, strict=True) if ko
                }
                await repository.save_translations(saved)
                done += len(saved)
                if i + BATCH < len(pending):
                    await asyncio.sleep(PAUSE_SECONDS)
            print(f"번역 {done}/{len(pending)}건")
        await session.commit()
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main(apply="--apply" in sys.argv[1:])))
