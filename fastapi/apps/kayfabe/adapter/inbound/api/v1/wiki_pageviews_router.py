"""선수 위키 조회수 라우터 — 기록 페이지의 관심도 선과 주간 급상승 목록.

`/data-center` 아래에 둔다 — 공개 캐시 목록(`data-center/.+`)이 그대로 덮는다.

**예측에 쓰는 자리가 아니다.** 화면용이라 대회 날짜로 자르지 않는다 — 예측에 쓸 때의
누수 규칙은 `wiki_pageview_orm` 독스트링에 있다.
"""

from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, HTTPException, Query

from kayfabe.adapter.inbound.api.schemas.wiki_pageviews_schema import (
    PageviewPointSchema,
    PageviewRiserSchema,
    PageviewRisersSchema,
    RiserHeadlineSchema,
    RiserTagSchema,
    WrestlerPageviewsSchema,
)
from kayfabe.app.dtos.wiki_pageviews_dto import (
    PageviewRisersResponse,
    WrestlerPageviewsResponse,
)
from kayfabe.app.ports.input.wiki_pageviews_use_case import WikiPageviewsUseCase
from kayfabe.dependencies.wiki_pageviews_provider import get_wiki_pageviews

logger = logging.getLogger("uvicorn.error")

wiki_pageviews_router = APIRouter(prefix="/data-center", tags=["data-center"])


@wiki_pageviews_router.get(
    "/pageviews/risers",
    response_model=PageviewRisersSchema,
    response_model_by_alias=True,
)
async def list_pageview_risers(
    limit: int = Query(default=10, ge=1, le=50),
    use_case: WikiPageviewsUseCase = Depends(get_wiki_pageviews),
):
    """이번 주 주목도 급상승 — 받아 둔 마지막 날까지 이레 대 그 앞 이레.

    지난주 합계가 `minBaseline` 아래거나 두 주 중 하루라도 빈 선수는 뺀다.
    `compared`가 순위의 분모다.
    """
    logger.info("[WikiPageviewsRouter] list_pageview_risers | limit=%d", limit)
    return risers_to_schema(await use_case.list_risers(limit=limit))


@wiki_pageviews_router.get(
    "/wrestlers/{wrestler_name}/pageviews",
    response_model=WrestlerPageviewsSchema,
    response_model_by_alias=True,
)
async def get_wrestler_pageviews(
    wrestler_name: str,
    days: int = Query(default=90, ge=7, le=180),
    use_case: WikiPageviewsUseCase = Depends(get_wiki_pageviews),
):
    """선수 위키 문서의 날짜별 조회수(`wrestlers.name` 기준). 창에 값이 없으면 404."""
    logger.info(
        "[WikiPageviewsRouter] get_wrestler_pageviews | name=%s days=%d",
        wrestler_name,
        days,
    )
    result = await use_case.get_wrestler_pageviews(wrestler_name, days=days)
    if result is None:
        raise HTTPException(status_code=404, detail="조회수 기록이 없습니다")
    return wrestler_pageviews_to_schema(result)


def wrestler_pageviews_to_schema(
    dto: WrestlerPageviewsResponse,
) -> WrestlerPageviewsSchema:
    return WrestlerPageviewsSchema(
        wrestler_name=dto.wrestler_name,
        start=dto.start,
        end=dto.end,
        points=[PageviewPointSchema(day=p.day, views=p.views) for p in dto.points],
        week_total=dto.week_total,
        week_days=dto.week_days,
    )


def risers_to_schema(dto: PageviewRisersResponse) -> PageviewRisersSchema:
    return PageviewRisersSchema(
        current_start=dto.current_start,
        current_end=dto.current_end,
        previous_start=dto.previous_start,
        previous_end=dto.previous_end,
        min_baseline=dto.min_baseline,
        compared=dto.compared,
        risers=[
            PageviewRiserSchema(
                wrestler_name=r.wrestler_name,
                current_views=r.current_views,
                previous_views=r.previous_views,
                ratio=r.ratio,
                article_title=r.article_title,
                tags=[
                    RiserTagSchema(kind=t.kind, label=t.label, on=t.on) for t in r.tags
                ],
                headlines=[
                    RiserHeadlineSchema(
                        source=h.source,
                        title=h.title,
                        url=h.url,
                        published_at=h.published_at,
                        title_ko=h.title_ko,
                        category=h.category,
                        show=h.show,
                        matched_in=h.matched_in,
                    )
                    for h in r.headlines
                ],
            )
            for r in dto.risers
        ],
    )
