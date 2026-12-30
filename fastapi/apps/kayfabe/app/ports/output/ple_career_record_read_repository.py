"""역대 PLE 전적 **읽기** 포트 — 화면이 쓴다.

적재 포트와 나눈 이유는 `title_reign_read_repository`와 같다.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from kayfabe.domain.services.ple_career_results import YearRecord


class PleCareerRecordReadRepository(ABC):
    @abstractmethod
    async def article_title(self, wrestler_name: str) -> str | None:
        """명부 이름 → 그 선수의 위키 문서 제목. 프로필이 없으면 `None`."""
        ...

    @abstractmethod
    async def yearly(self, article_title: str) -> list[YearRecord]:
        """그 문서 제목의 연도별 전적(연도순). 행이 없으면 빈 목록."""
        ...

    @abstractmethod
    async def roster_yearly(self) -> dict[str, list[YearRecord]]:
        """**지금 명부에 있는** 선수 이름 → 연도별 전적. 순위표가 쓴다."""
        ...
