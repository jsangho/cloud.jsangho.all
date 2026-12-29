"""선수 위키 프로필 라우터 — 기록 페이지의 프로필 칸.

`/data-center` 아래에 둔다 — 공개 캐시 목록(`data-center/.+`)이 그대로 덮는다.
조회수 라우터(`wiki_pageviews_router`)와 같은 `/wrestlers/{name}/…` 자리다.
"""

from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, HTTPException

from kayfabe.adapter.inbound.api.schemas.wrestler_wiki_profile_schema import (
    WrestlerWikiProfileSchema,
)
from kayfabe.app.ports.input.wrestler_wiki_profile_use_case import (
    WrestlerWikiProfileUseCase,
)
from kayfabe.dependencies.wrestler_wiki_profile_provider import (
    get_wrestler_wiki_profile_use_case,
)

logger = logging.getLogger("uvicorn.error")

wrestler_wiki_profile_router = APIRouter(prefix="/data-center", tags=["data-center"])


@wrestler_wiki_profile_router.get(
    "/wrestlers/{wrestler_name}/wiki",
    response_model=WrestlerWikiProfileSchema,
    response_model_by_alias=True,
)
async def get_wrestler_wiki_profile(
    wrestler_name: str,
    use_case: WrestlerWikiProfileUseCase = Depends(get_wrestler_wiki_profile_use_case),
):
    """선수 영어 위키백과 프로필(`wrestlers.name` 기준). 수집 전이면 404."""
    logger.info(
        "[WrestlerWikiProfileRouter] get_wrestler_wiki_profile | name=%s",
        wrestler_name,
    )
    result = await use_case.get_profile(wrestler_name)
    if result is None:
        raise HTTPException(status_code=404, detail="위키 프로필이 없습니다")
    return WrestlerWikiProfileSchema(
        name=result.name,
        title=result.title,
        url=result.url,
        revision=result.revision,
        ring_names=result.ring_names,
        debut=result.debut,
        retired=result.retired,
        summary_ko=result.summary_ko,
        fetched_at=result.fetched_at,
    )
