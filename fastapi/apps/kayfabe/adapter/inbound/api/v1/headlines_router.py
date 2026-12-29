"""레슬링 매체 헤드라인 라우터 — `/news` 화면과 선수·대회 페이지의 「관련 기사」.

`/data-center` 아래에 둔다 — 공개 캐시 목록(`data-center/.+`)이 그대로 덮는다.
제목·출처·링크만 준다. 본문은 없다 — 누르면 매체 원문으로 간다.
위클리·PLE 리포트는 `/headlines/summary` 가 한국어 **요약**을 준다(본문 번역은 하지 않는다).
"""

from __future__ import annotations

from datetime import date
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query

from kayfabe.adapter.inbound.api.schemas.headline_summary_schema import (
    HeadlineSummarySchema,
)
from kayfabe.adapter.inbound.api.schemas.wiki_pageviews_schema import (
    HeadlinePageSchema,
    RiserHeadlineSchema,
)
from kayfabe.app.ports.input.headline_summary_use_case import (
    HeadlineNotFoundError,
    HeadlineSummaryUnavailableError,
    HeadlineSummaryUseCase,
)
from kayfabe.app.ports.input.headlines_use_case import HeadlinesUseCase
from kayfabe.app.ports.output.headline_read_repository import HeadlineQuery
from kayfabe.dependencies.headline_summary_provider import (
    get_headline_summary_use_case,
)
from kayfabe.dependencies.headlines_provider import get_headlines

headlines_router = APIRouter(prefix="/data-center", tags=["data-center"])


@headlines_router.get("/headlines", response_model=HeadlinePageSchema)
async def list_headlines(
    category: Literal["weekly", "ple", "news"] | None = Query(default=None),
    show: str | None = Query(default=None, max_length=60),
    name: str | None = Query(default=None, min_length=2, max_length=100),
    start: date | None = Query(default=None),
    end: date | None = Query(default=None),
    limit: int = Query(default=30, ge=1, le=100),
    offset: int = Query(default=0, ge=0, le=5000),
    use_case: HeadlinesUseCase = Depends(get_headlines),
) -> HeadlinePageSchema:
    page = await use_case.search(
        HeadlineQuery(
            category=category,
            show=show,
            name=name,
            start=start,
            end=end,
            limit=limit,
            offset=offset,
        )
    )
    return HeadlinePageSchema(
        items=[
            RiserHeadlineSchema(
                source=h.source,
                title=h.title,
                url=h.url,
                published_at=h.published_at,
                title_ko=h.title_ko,
                category=h.category,
                show=h.show,
            )
            for h in page.items
        ],
        total=page.total,
    )


@headlines_router.get("/headlines/summary", response_model=HeadlineSummarySchema)
async def summarize_headline(
    url: str = Query(min_length=8, max_length=1000),
    use_case: HeadlineSummaryUseCase = Depends(get_headline_summary_use_case),
) -> HeadlineSummarySchema:
    """위클리·PLE 리포트 기사의 한국어 요약. 처음 요청 때 만들어 저장하고 이후엔 저장본."""
    try:
        summary = await use_case.summarize(url)
    except HeadlineNotFoundError as exc:
        raise HTTPException(
            status_code=404, detail="요약할 수 있는 기사가 아닙니다."
        ) from exc
    except HeadlineSummaryUnavailableError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return HeadlineSummarySchema(
        url=summary.url,
        title=summary.title,
        title_ko=summary.title_ko,
        source=summary.source,
        summary_ko=summary.summary_ko,
        generated_at=summary.generated_at,
    )
