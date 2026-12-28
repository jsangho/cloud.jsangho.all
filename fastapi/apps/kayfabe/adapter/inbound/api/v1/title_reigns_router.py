"""벨트별 역대 재위 라우터.

`/data-center` 아래에 둔다 — 누구에게나 같은 답이라 공개 캐시 목록
(`public_cache._PUBLIC_GET_PATHS`의 `data-center/.+`)이 그대로 덮는다.
DTO → 스키마 매핑은 `data_center_router`와 같이 **여기서** 한다.
"""

from __future__ import annotations

import logging

from fastapi import APIRouter, Depends

from kayfabe.adapter.inbound.api.schemas.title_reigns_schema import (
    BeltReignsSchema,
    LongestReignSchema,
    TitleReignRowSchema,
    TitleReignSummarySchema,
)
from kayfabe.app.dtos.title_reigns_dto import BeltReignsResponse
from kayfabe.app.ports.input.title_reigns_use_case import TitleReignsUseCase
from kayfabe.dependencies.title_reigns_provider import get_title_reigns

logger = logging.getLogger("uvicorn.error")

title_reigns_router = APIRouter(prefix="/data-center", tags=["data-center"])


@title_reigns_router.get(
    "/championships/{belt_name}/reigns",
    response_model=BeltReignsSchema,
    response_model_by_alias=True,
)
async def get_belt_reigns(
    belt_name: str,
    use_case: TitleReignsUseCase = Depends(get_title_reigns),
):
    """위키 타이틀 이력 문서에서 옮긴 역대 재위(문서 순서 = 오래된 것부터).

    `belt_name`은 **현 챔피언 보드가 쓰는 이름**이다(`title_reigns.belt_name`과 같다).
    이력을 못 옮긴 벨트는 404가 아니라 빈 `reigns`와 `summary: null`이다.
    """
    logger.info("[TitleReignsRouter] get_belt_reigns | belt=%s", belt_name)
    return belt_reigns_to_schema(await use_case.get_belt_reigns(belt_name))


def belt_reigns_to_schema(dto: BeltReignsResponse) -> BeltReignsSchema:
    summary = dto.summary
    return BeltReignsSchema(
        belt_name=dto.belt_name,
        today=dto.today,
        source_title=dto.source_title,
        source_revision=dto.source_revision,
        reigns=[
            TitleReignRowSchema(
                order=r.order,
                champion=r.champion,
                is_vacancy=r.is_vacancy,
                reign_number=r.reign_number,
                won_on=r.won_on,
                days=r.days,
                is_current=r.is_current,
                event=r.event,
                location=r.location,
            )
            for r in dto.reigns
        ],
        summary=None
        if summary is None
        else TitleReignSummarySchema(
            reign_count=summary.reign_count,
            champion_count=summary.champion_count,
            longest=None
            if summary.longest is None
            else LongestReignSchema(
                champion=summary.longest.champion,
                days=summary.longest.days,
                is_current=summary.longest.is_current,
            ),
            most_reigns=list(summary.most_reigns),
            most_reigns_count=summary.most_reigns_count,
            undated=summary.undated,
        ),
    )
