"""위키 문서 일별 조회수 출력 포트 (Wikimedia Pageviews)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date


class PageviewPort(ABC):
    @abstractmethod
    async def daily(
        self, article: str, start: date, end: date
    ) -> dict[date, int] | None:
        """`start`~`end`(둘 다 포함)의 사람 조회수. 데이터가 없는 날은 키가 없다.

        요청이 실패하면 `None` — "조회 0회"와 "못 읽었다"를 섞지 않는다.
        """
        ...
