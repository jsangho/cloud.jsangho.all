"""선수 위키 조회수 **읽기** 포트 — 화면이 쓴다.

적재 포트(`WikiPageviewRepository`)와 나눈 이유는 `title_reign_read_repository`와 같다.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date

from kayfabe.domain.services.pageview_trend import WeekTotal


class WikiPageviewReadRepository(ABC):
    @abstractmethod
    async def latest_collected_day(self) -> date | None:
        """표 전체에서 받아 둔 마지막 날. 표가 비었으면 `None`."""
        ...

    @abstractmethod
    async def daily_views(
        self, wrestler_name: str, start: date, end: date
    ) -> list[tuple[date, int]]:
        """그 선수의 날짜별 조회수(양 끝 포함, 날짜순). 문서가 둘이면 날마다 더한다."""
        ...

    @abstractmethod
    async def totals_between(self, start: date, end: date) -> dict[str, WeekTotal]:
        """선수별 합계와 값이 있던 날 수(양 끝 포함)."""
        ...
