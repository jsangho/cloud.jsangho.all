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
        """선수별 합계와 값이 있던 날 수(양 끝 포함).

        **지금 명부(`wrestlers`)에 있는 선수만** 담는다. 조회수 행은 명부에서 빠진
        뒤에도 남기 때문에(방출·이적), 거르지 않으면 떠난 선수가 급상승에 오른다 —
        방출 소식이 곧 조회수 급등의 원인이라 오히려 상위에 잘 걸린다.
        """
        ...

    @abstractmethod
    async def article_titles(self, wrestler_names: list[str]) -> dict[str, str]:
        """선수 이름 → 그 조회수를 센 영어 위키백과 문서 제목.

        한 선수에 문서가 둘이면(개명·이동) 조회수 합이 큰 쪽 하나. 행이 없는 이름은
        빠진다. 화면이 선수 사진(위키미디어 공용 자유 라이선스)을 찾을 때 쓴다 —
        링네임으로 다시 찾으면 동명이인·동음이의 문서를 집는다.
        """
        ...
