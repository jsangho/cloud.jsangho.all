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
