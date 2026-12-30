"""역대 PLE 전적 응답 스키마."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class PleYearRecordSchema(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    year: int
    """대회가 열린 해. 통산 칸은 `0`."""
    wins: int
    losses: int
    draws: int
    """무승부·무효. 승률 분모에 넣지 않는다."""
    win_rate: float | None = Field(alias="winRate")


class PleCareerRecordSchema(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    name: str
    """`wrestlers.name`."""
    article_title: str = Field(alias="articleTitle")
    """결과표에서 이 선수를 가린 영어 위키백과 문서 제목."""
    total: PleYearRecordSchema
    years: list[PleYearRecordSchema]


class PleLeaderRowSchema(BaseModel):
    name: str
    """`wrestlers.name`."""
    value: float
    """순위를 정한 값 — 승수·경기 수·햇수는 정수, 승률은 0~1."""
    wins: int
    losses: int
    draws: int


class PleLeaderboardSchema(BaseModel):
    key: str
    title: str
    note: str
    rows: list[PleLeaderRowSchema]


class PleMatchPersonSchema(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    name: str
    wrestler_name: str | None = Field(alias="wrestlerName")
    """명부 선수면 그 이름(기록 페이지 링크용)."""


class PleMatchSchema(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    event_title: str = Field(alias="eventTitle")
    """영어 위키백과 대회 문서 제목."""
    outcome: str
    """이 선수의 결과 — `win` · `loss` · `draw`."""
    winners: list[PleMatchPersonSchema]
    losers: list[PleMatchPersonSchema]
    drawn: list[PleMatchPersonSchema]


class PleYearMatchesSchema(BaseModel):
    name: str
    year: int
    matches: list[PleMatchSchema]
