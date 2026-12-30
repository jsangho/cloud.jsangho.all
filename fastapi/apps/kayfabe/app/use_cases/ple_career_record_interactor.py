"""역대 PLE 전적 유스케이스 — 적재 스크립트가 채운 결과를 연도별로 낸다."""

from __future__ import annotations

import logging
from datetime import date

from kayfabe.app.dtos.ple_career_record_dto import (
    PleCareerRecordResponse,
    PleLeaderboardResponse,
    PleLeaderRowResponse,
    PleYearRecordResponse,
)
from kayfabe.app.ports.input.ple_career_record_use_case import PleCareerRecordUseCase
from kayfabe.app.ports.output.ple_career_record_read_repository import (
    PleCareerRecordReadRepository,
)
from kayfabe.domain.services.ple_career_results import YearRecord, career_total
from kayfabe.domain.services.ple_leaderboards import ple_leaderboards

logger = logging.getLogger("uvicorn.error")


def _year(record: YearRecord) -> PleYearRecordResponse:
    return PleYearRecordResponse(
        year=record.year,
        wins=record.wins,
        losses=record.losses,
        draws=record.draws,
        win_rate=record.win_rate,
    )


class PleCareerRecordInteractor(PleCareerRecordUseCase):
    def __init__(self, *, repository: PleCareerRecordReadRepository) -> None:
        self._repository = repository

    async def get_record(self, wrestler_name: str) -> PleCareerRecordResponse | None:
        name = wrestler_name.strip()
        logger.info("[PleCareerRecordInteractor] get_record | name=%s", name)
        title = await self._repository.article_title(name)
        if title is None:
            return None
        years = await self._repository.yearly(title)
        if not years:
            return None
        return PleCareerRecordResponse(
            name=name,
            article_title=title,
            total=_year(career_total(years)),
            years=[_year(y) for y in years],
        )

    async def leaderboards(self) -> list[PleLeaderboardResponse]:
        records = await self._repository.roster_yearly()
        boards = ple_leaderboards(records, date.today().year)
        logger.info(
            "[PleCareerRecordInteractor] leaderboards | wrestlers=%d boards=%d",
            len(records),
            len(boards),
        )
        return [
            PleLeaderboardResponse(
                key=b.key,
                title=b.title,
                note=b.note,
                rows=[
                    PleLeaderRowResponse(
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
