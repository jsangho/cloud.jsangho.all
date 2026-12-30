"""경기별 「AI가 읽은 대회 전 보도」 라우터 — PLE 페이지 경기 카드 아래 몇 줄.

`/data-center` 아래에 둔다 — 공개 캐시 목록(`data-center/.+`)이 그대로 덮는다.
"""

from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, HTTPException

from kayfabe.adapter.inbound.api.schemas.match_press_schema import (
    EventPressSchema,
    MatchPressSchema,
    PressArticleSchema,
)
from kayfabe.app.ports.input.match_press_use_case import MatchPressUseCase
from kayfabe.dependencies.match_press_provider import get_match_press_use_case

logger = logging.getLogger("uvicorn.error")

match_press_router = APIRouter(prefix="/data-center", tags=["data-center"])


@match_press_router.get(
    "/events/{event_slug}/press",
    response_model=EventPressSchema,
    response_model_by_alias=True,
)
async def get_event_press(
    event_slug: str,
    use_case: MatchPressUseCase = Depends(get_match_press_use_case),
):
    """대회 전에 코퍼스에 들어간 보도 중 경기 참가자를 제목에 언급한 것. 대회가 없으면 404."""
    logger.info("[MatchPressRouter] get_event_press | slug=%s", event_slug)
    result = await use_case.get_event_press(event_slug)
    if result is None:
        raise HTTPException(status_code=404, detail="대회가 없습니다")
    return EventPressSchema(
        slug=result.slug,
        matches=[
            MatchPressSchema(
                match_key=m.match_key,
                articles=[
                    PressArticleSchema(
                        title=a.title,
                        url=a.url,
                        source=a.source,
                        collected_at=a.collected_at,
                    )
                    for a in m.articles
                ],
            )
            for m in result.matches
        ],
    )
