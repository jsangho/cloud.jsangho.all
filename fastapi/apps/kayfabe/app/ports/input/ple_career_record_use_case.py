"""역대 PLE 전적 입력 포트."""

from __future__ import annotations

from abc import ABC, abstractmethod

from kayfabe.app.dtos.ple_career_record_dto import (
    PleCareerRecordResponse,
    PleLeaderboardResponse,
    PleYearMatchesResponse,
)


class PleCareerRecordUseCase(ABC):
    @abstractmethod
    async def get_record(self, wrestler_name: str) -> PleCareerRecordResponse | None:
        """연도별 통산 전적. 위키 프로필이 없거나 PLE 기록이 없으면 `None`."""
        ...

    @abstractmethod
    async def leaderboards(self) -> list[PleLeaderboardResponse]:
        """명부 선수의 PLE 순위표 여럿. 기록이 없으면 빈 목록."""
        ...

    @abstractmethod
    async def year_matches(
        self, wrestler_name: str, year: int
    ) -> PleYearMatchesResponse | None:
        """그해 PLE 경기 목록. 프로필이 없거나 그해 경기가 없으면 `None`."""
        ...
