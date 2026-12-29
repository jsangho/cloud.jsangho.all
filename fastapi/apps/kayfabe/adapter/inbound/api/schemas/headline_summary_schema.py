"""기사 요약 응답 스키마 — `/news` 팝업. 필드는 camelCase 별칭으로 나간다."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class HeadlineSummarySchema(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    url: str
    title: str
    title_ko: str | None = Field(default=None, alias="titleKo")
    source: str
    summary_ko: str = Field(alias="summaryKo")
    generated_at: str = Field(alias="generatedAt")
