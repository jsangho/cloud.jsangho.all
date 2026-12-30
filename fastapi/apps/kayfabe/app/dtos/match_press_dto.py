"""경기별 대회 전 보도 DTO. Pydantic을 모른다 — 매핑은 라우터가 한다."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PressArticleResponse:
    title: str
    url: str
    source: str
    #: 코퍼스에 들어간 시각(ISO · UTC) — 이 시각이 대회 전이라 근거가 될 수 있었다.
    collected_at: str


@dataclass(frozen=True)
class MatchPressResponse:
    match_key: str
    articles: list[PressArticleResponse]


@dataclass(frozen=True)
class EventPressResponse:
    slug: str
    matches: list[MatchPressResponse]
