"""선수 위키 조회수 DTO. Pydantic을 모른다 — 매핑은 라우터가 한다."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PageviewPointResponse:
    #: ISO 날짜(UTC 기준 하루 — 위키미디어가 그렇게 센다).
    day: str
    views: int


@dataclass(frozen=True)
class WrestlerPageviewsResponse:
    wrestler_name: str
    #: 창의 양 끝(ISO). 끝은 표 전체의 마지막 날이다.
    start: str
    end: str
    points: list[PageviewPointResponse]
    #: 끝 날을 포함한 최근 7일 합계와, 그중 값이 있던 날 수(분모).
    week_total: int
    week_days: int


@dataclass(frozen=True)
class PageviewRiserResponse:
    wrestler_name: str
    current_views: int
    previous_views: int
    ratio: float


@dataclass(frozen=True)
class PageviewRisersResponse:
    #: 표가 비었으면 네 날짜 모두 `None`이고 `risers`는 빈 목록이다.
    current_start: str | None
    current_end: str | None
    previous_start: str | None
    previous_end: str | None
    #: 지난주 합계가 이 값 아래면 순위에 넣지 않는다.
    min_baseline: int
    #: 비교 대상이 된 선수 수 — 순위의 분모.
    compared: int
    risers: list[PageviewRiserResponse]
