"""대회 위키 첫머리 응답 스키마."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class EventWikiProfileSchema(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    slug: str
    """`ple_events.slug`."""
    title: str
    """영어 위키백과 정규 문서 제목."""
    url: str
    """출처 링크 — 첫머리 글과 요약은 CC BY-SA라 화면에 이 링크를 단다."""
    revision: int | None
    """읽은 개정본 id."""
    summary_ko: str | None = Field(alias="summaryKo")
    """첫머리 3~4문장 한국어 요약(기계 생성). 아직 없으면 `null`."""
    fetched_at: str | None = Field(alias="fetchedAt")
