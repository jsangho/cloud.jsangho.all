"""기사 요약 응답 DTO — `/news` 팝업."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class HeadlineSummaryResponse:
    url: str
    title: str
    #: 기계 번역 제목 — 없으면 화면이 원문 제목을 낸다.
    title_ko: str | None
    source: str
    #: 평문 요약. 줄마다 `- ` 로 시작한다.
    summary_ko: str
    #: 요약을 만든 시각(ISO 8601).
    generated_at: str
