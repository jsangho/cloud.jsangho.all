"""벨트별 역대 재위 응답 스키마. 모르는 값은 `None`으로 나간다 — 0으로 채우지 않는다."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class _Camel(BaseModel):
    model_config = ConfigDict(populate_by_name=True)


class TitleReignRowSchema(_Camel):
    order: int
    champion: str | None = None
    """공석이면 `None`."""
    is_vacancy: bool = Field(alias="isVacancy")
    reign_number: int | None = Field(default=None, alias="reignNumber")
    won_on: str | None = Field(default=None, alias="wonOn")
    """재위는 획득일, 공석은 공석이 된 날. 날이 없는 옛 기록은 `None`."""
    days: int | None = None
    """끝난 재위는 위키 표의 값, 지금 재위는 `today`까지 센 값. 공석·모름은 `None`."""
    is_current: bool = Field(alias="isCurrent")
    event: str | None = None
    location: str | None = None


class LongestReignSchema(_Camel):
    champion: str
    days: int
    is_current: bool = Field(alias="isCurrent")


class TitleReignSummarySchema(_Camel):
    reign_count: int = Field(alias="reignCount")
    champion_count: int = Field(alias="championCount")
    longest: LongestReignSchema | None = None
    most_reigns: list[str] = Field(alias="mostReigns")
    """가장 많이 든 챔피언들 — 동률이면 전부."""
    most_reigns_count: int = Field(alias="mostReignsCount")
    undated: int
    """일수를 몰라 최장 재위 비교에서 빠진 재위 수."""


class BeltReignsSchema(_Camel):
    belt_name: str = Field(alias="beltName")
    today: str
    source_title: str | None = Field(default=None, alias="sourceTitle")
    source_revision: str | None = Field(default=None, alias="sourceRevision")
    reigns: list[TitleReignRowSchema]
    """문서 순서(오래된 것부터). 행이 없으면 빈 목록."""
    summary: TitleReignSummarySchema | None = None
