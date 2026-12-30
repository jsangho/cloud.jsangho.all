"""역대 PLE 전적 라우터 — 기록 페이지의 연도별 전적 표.

`/data-center` 아래에 둔다 — 공개 캐시 목록(`data-center/.+`)이 그대로 덮는다.
"""

from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, HTTPException

from kayfabe.adapter.inbound.api.schemas.ple_career_record_schema import (
    PleCareerRecordSchema,
    PleLeaderboardSchema,
    PleLeaderRowSchema,
    PleMatchPersonSchema,
    PleMatchSchema,
    PleYearMatchesSchema,
    PleYearRecordSchema,
)
from kayfabe.app.dtos.ple_career_record_dto import (
    PleMatchPersonResponse,
    PleYearRecordResponse,
)
from kayfabe.app.ports.input.ple_career_record_use_case import PleCareerRecordUseCase
from kayfabe.dependencies.ple_career_record_provider import (
    get_ple_career_record_use_case,
)

logger = logging.getLogger("uvicorn.error")

ple_career_record_router = APIRouter(prefix="/data-center", tags=["data-center"])


def _year(dto: PleYearRecordResponse) -> PleYearRecordSchema:
    return PleYearRecordSchema(
        year=dto.year,
        wins=dto.wins,
        losses=dto.losses,
        draws=dto.draws,
        win_rate=dto.win_rate,
    )


@ple_career_record_router.get(
    "/wrestlers/{wrestler_name}/ple-record",
    response_model=PleCareerRecordSchema,
    response_model_by_alias=True,
)
async def get_wrestler_ple_record(
    wrestler_name: str,
    use_case: PleCareerRecordUseCase = Depends(get_ple_career_record_use_case),
):
    """역대 PLE 통산·연도별 전적(위키 결과표 기준). 기록이 없으면 404."""
    logger.info(
        "[PleCareerRecordRouter] get_wrestler_ple_record | name=%s", wrestler_name
    )
    result = await use_case.get_record(wrestler_name)
    if result is None:
        raise HTTPException(status_code=404, detail="PLE 전적이 없습니다")
    return PleCareerRecordSchema(
        name=result.name,
        article_title=result.article_title,
        total=_year(result.total),
        years=[_year(y) for y in result.years],
    )


@ple_career_record_router.get(
    "/ple-leaderboards",
    response_model=list[PleLeaderboardSchema],
)
async def get_ple_leaderboards(
    use_case: PleCareerRecordUseCase = Depends(get_ple_career_record_use_case),
):
    """명부 선수의 역대 PLE 순위표 여럿(위키 결과표 기준). 기록이 없으면 빈 목록."""
    boards = await use_case.leaderboards()
    return [
        PleLeaderboardSchema(
            key=b.key,
            title=b.title,
            note=b.note,
            rows=[
                PleLeaderRowSchema(
                    name=r.name,
                    value=r.value,
                    wins=r.wins,
                    losses=r.losses,
                    draws=r.draws,
                )
                for r in b.rows
            ],
        )
        for b in boards
    ]


def _person(dto: PleMatchPersonResponse) -> PleMatchPersonSchema:
    return PleMatchPersonSchema(name=dto.name, wrestler_name=dto.wrestler_name)


@ple_career_record_router.get(
    "/wrestlers/{wrestler_name}/ple-record/{year}",
    response_model=PleYearMatchesSchema,
    response_model_by_alias=True,
)
async def get_wrestler_ple_year_matches(
    wrestler_name: str,
    year: int,
    use_case: PleCareerRecordUseCase = Depends(get_ple_career_record_use_case),
):
    """그해 PLE 경기 목록 — 연도별 전적 표의 팝업. 그해 경기가 없으면 404."""
    result = await use_case.year_matches(wrestler_name, year)
    if result is None:
        raise HTTPException(status_code=404, detail="그해 PLE 경기가 없습니다")
    return PleYearMatchesSchema(
        name=result.name,
        year=result.year,
        matches=[
            PleMatchSchema(
                event_title=m.event_title,
                outcome=m.outcome,
                winners=[_person(p) for p in m.winners],
                losers=[_person(p) for p in m.losers],
                drawn=[_person(p) for p in m.drawn],
            )
            for m in result.matches
        ],
    )
