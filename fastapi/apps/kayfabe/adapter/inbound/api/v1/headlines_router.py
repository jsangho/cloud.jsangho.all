"""레슬링 매체 헤드라인 라우터 — `/news` 화면과 선수·대회 페이지의 「관련 기사」.

`/data-center` 아래에 둔다 — 공개 캐시 목록(`data-center/.+`)이 그대로 덮는다.
제목·출처·링크만 준다. 본문은 없다 — 누르면 매체 원문으로 간다.
"""

from __future__ import annotations

from datetime import date
from typing import Literal

from fastapi import APIRouter, Depends, Query

from kayfabe.adapter.inbound.api.schemas.wiki_pageviews_schema import (
    HeadlinePageSchema,
    RiserHeadlineSchema,
)
from kayfabe.app.ports.input.headlines_use_case import HeadlinesUseCase
from kayfabe.app.ports.output.headline_read_repository import HeadlineQuery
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
