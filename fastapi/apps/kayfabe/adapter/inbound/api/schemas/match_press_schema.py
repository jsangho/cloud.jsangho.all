"""경기별 대회 전 보도 응답 스키마."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class PressArticleSchema(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    title: str
    url: str
    source: str
    """매체 도메인."""
    collected_at: str = Field(alias="collectedAt")
    """코퍼스에 들어간 시각 — 대회 전이라 AI 가 읽을 수 있었다."""


class MatchPressSchema(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    match_key: str = Field(alias="matchKey")
    articles: list[PressArticleSchema]


class EventPressSchema(BaseModel):
    slug: str
    matches: list[MatchPressSchema]
    """기사가 붙은 경기만."""
