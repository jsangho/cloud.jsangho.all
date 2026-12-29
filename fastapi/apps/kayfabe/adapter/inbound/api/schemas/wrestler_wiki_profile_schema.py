"""선수 위키 프로필 응답 스키마."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class WrestlerWikiProfileSchema(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    name: str
    """`wrestlers.name`."""
    title: str
    """영어 위키백과 정규 문서 제목."""
    url: str
    """출처 링크 — 첫머리 글과 요약은 CC BY-SA라 화면에 이 링크를 단다."""
    revision: int | None
    """읽은 개정본 id."""
    ring_names: list[str] = Field(alias="ringNames")
    """정보 상자의 링네임. 깔끔히 읽히지 않았으면 빈 목록."""
    debut: str | None
    """위키에 적힌 그대로(`2007` · `March 4, 2007`)."""
    retired: str | None
    summary_ko: str | None = Field(alias="summaryKo")
    """첫머리 3~4문장 한국어 요약(기계 생성). 아직 없으면 `null`."""
    fetched_at: str | None = Field(alias="fetchedAt")
