"""역대 PLE 전적 입력 포트."""

from __future__ import annotations

from abc import ABC, abstractmethod

from kayfabe.app.dtos.ple_career_record_dto import PleCareerRecordResponse


class PleCareerRecordUseCase(ABC):
    @abstractmethod
    async def get_record(self, wrestler_name: str) -> PleCareerRecordResponse | None:
        """연도별 통산 전적. 위키 프로필이 없거나 PLE 기록이 없으면 `None`."""
        ...
