"""대회 위키 첫머리 DTO. Pydantic을 모른다 — 매핑은 라우터가 한다."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class EventWikiProfileResponse:
    slug: str
    title: str
    url: str
    revision: int | None
    summary_ko: str | None
    #: ISO 시각(UTC). 저장 시각을 모르면 `None`.
    fetched_at: str | None
