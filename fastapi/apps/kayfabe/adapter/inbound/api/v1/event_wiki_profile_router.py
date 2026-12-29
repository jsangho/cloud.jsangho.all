"""대회 위키 첫머리 라우터 — 결과 상세 페이지의 「대회 소개」.

`/data-center` 아래에 둔다 — 공개 캐시 목록(`data-center/.+`)이 그대로 덮는다.
선수판(`wrestler_wiki_profile_router`)의 `/wrestlers/{name}/wiki`와 짝이다.
"""

from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, HTTPException

from kayfabe.adapter.inbound.api.schemas.event_wiki_profile_schema import (
    EventWikiProfileSchema,
)
from kayfabe.app.ports.input.event_wiki_profile_use_case import (
    EventWikiProfileUseCase,
)
from kayfabe.dependencies.event_wiki_profile_provider import (
    get_event_wiki_profile_use_case,
)

logger = logging.getLogger("uvicorn.error")

event_wiki_profile_router = APIRouter(prefix="/data-center", tags=["data-center"])


@event_wiki_profile_router.get(
    "/events/{event_slug}/wiki",
    response_model=EventWikiProfileSchema,
    response_model_by_alias=True,
)
async def get_event_wiki_profile(
    event_slug: str,
    use_case: EventWikiProfileUseCase = Depends(get_event_wiki_profile_use_case),
):
    """대회 영어 위키백과 첫머리 요약(`ple_events.slug` 기준). 수집 전이면 404."""
    logger.info("[EventWikiProfileRouter] get_event_wiki_profile | slug=%s", event_slug)
    result = await use_case.get_profile(event_slug)
    if result is None:
        raise HTTPException(status_code=404, detail="대회 위키 소개가 없습니다")
    return EventWikiProfileSchema(
        slug=result.slug,
        title=result.title,
        url=result.url,
        revision=result.revision,
        summary_ko=result.summary_ko,
        fetched_at=result.fetched_at,
    )
