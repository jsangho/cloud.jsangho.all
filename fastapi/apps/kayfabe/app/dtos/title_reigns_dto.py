"""벨트별 역대 재위 DTO. Pydantic을 모른다 — 매핑은 라우터가 한다."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TitleReignRowResponse:
    order: int
    #: 공석이면 `None`.
    champion: str | None
    is_vacancy: bool
    reign_number: int | None
    #: ISO 날짜. 날이 없는 옛 기록은 `None`.
    won_on: str | None
    #: 끝난 재위는 표의 값, 지금 재위는 오늘까지 센 값. 모르면 `None`.
    days: int | None
    is_current: bool
    event: str | None
    location: str | None


@dataclass(frozen=True)
class LongestReignResponse:
    champion: str
    days: int
    is_current: bool


@dataclass(frozen=True)
class TitleReignSummaryResponse:
    reign_count: int
    champion_count: int
    longest: LongestReignResponse | None
    most_reigns: tuple[str, ...]
    most_reigns_count: int
    undated: int


@dataclass(frozen=True)
class BeltReignsResponse:
    belt_name: str
    #: 일수를 센 기준일(KST · ISO).
    today: str
    #: 행이 없으면 `None`.
    source_title: str | None
    source_revision: str | None
    reigns: list[TitleReignRowResponse]
    #: 공석이 아닌 재위가 없으면 `None`.
    summary: TitleReignSummaryResponse | None
