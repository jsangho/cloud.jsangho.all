"""예측이 읽는 선수 위키 조회수 포트 — 날짜별 값 하나만 묻는다.

화면용 읽기 포트(`WikiPageviewReadRepository`)는 메서드가 넷이라, 예측 유스케이스가
쓰지도 않는 급상승·문서 제목까지 알게 된다. 쓰는 것만 따로 둔다(인터페이스 분리).
같은 PG 어댑터가 둘 다 구현한다.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date


class WikiInterestPort(ABC):
    @abstractmethod
    async def daily_views(
        self, wrestler_name: str, start: date, end: date
    ) -> list[tuple[date, int]]:
        """그 선수의 날짜별 조회수(양 끝 포함). 모르는 이름이면 빈 목록."""
        ...
