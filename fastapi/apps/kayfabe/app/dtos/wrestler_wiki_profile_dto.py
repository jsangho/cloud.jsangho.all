"""선수 위키 프로필 DTO. Pydantic을 모른다 — 매핑은 라우터가 한다."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class WrestlerWikiProfileResponse:
    name: str
    title: str
    url: str
    revision: int | None
    ring_names: list[str]
    debut: str | None
    retired: str | None
    summary_ko: str | None
    #: ISO 시각(UTC). 저장 시각을 모르면 `None`.
    fetched_at: str | None
