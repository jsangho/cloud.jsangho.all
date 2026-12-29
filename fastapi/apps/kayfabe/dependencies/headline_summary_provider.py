from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from core.matrix.grid_oracle_database_manager import get_db
from kayfabe.adapter.outbound.collectors.headline_feed_collector import FEEDS
from kayfabe.adapter.outbound.collectors.web_headline_article_reader import (
    WebHeadlineArticleReader,
    feed_hosts,
)
from kayfabe.adapter.outbound.pg.headline_summary_pg_repository import (
    HeadlineSummaryPgRepository,
)
from kayfabe.adapter.outbound.translation.llm_headline_summarizer import (
    LlmHeadlineSummarizer,
)
from kayfabe.app.ports.input.headline_summary_use_case import HeadlineSummaryUseCase
from kayfabe.app.use_cases.headline_summary_interactor import (
    HeadlineSummaryInteractor,
)
from ontology.adapter.outbound.groq_generator import DEFAULT_GROQ_MODEL
from ontology.adapter.outbound.httpx_robots_policy import HttpxRobotsPolicy
from ontology.adapter.outbound.httpx_web_page_fetcher import HttpxWebPageFetcher
from ontology.dependencies.groq_generation_provider import (
    get_groq_generation_use_case,
)

_ALLOWED_HOSTS = feed_hosts(FEEDS)


def get_headline_summary_use_case(
    db: AsyncSession = Depends(get_db),
) -> HeadlineSummaryUseCase:
    generator = get_groq_generation_use_case()
    return HeadlineSummaryInteractor(
        repository=HeadlineSummaryPgRepository(db=db),
        reader=WebHeadlineArticleReader(
            allowed_hosts=_ALLOWED_HOSTS,
            # 요청마다 새로 만든다 — 허브 판정기는 robots.txt를 못 읽은 결과(금지)도
            # 프로세스 내내 기억해서, 한 번의 일시 장애가 재기동 때까지 요약을 막는다.
            # 원문을 읽는 것은 주소당 처음 한 번뿐이라 robots.txt를 다시 받는 비용은 작다.
            robots=HttpxRobotsPolicy(),
            fetcher=HttpxWebPageFetcher(),
        ),
        summarizer=(
            LlmHeadlineSummarizer(generator, model=DEFAULT_GROQ_MODEL)
            if generator is not None
            else None
        ),
    )
