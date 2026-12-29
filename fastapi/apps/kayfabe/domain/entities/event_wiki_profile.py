"""PLE 대회 하나의 영어 위키백과 첫머리 — 수집 스크립트가 쓰고 결과 상세가 읽는다.

선수판(`wrestler_wiki_profile`)과 같은 계약이다. 요약(`summary_ko`)은 `lead_text`를
모델이 줄인 것이고, 그 원문이 바뀌면 다시 만들거나 비운다 — 다른 판의 원문으로 만든
요약을 새 원문 옆에 두지 않는다.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class EventWikiProfile:
    #: `ple_events.slug` — 화면이 찾는 열쇠.
    event_slug: str
    #: 리다이렉트를 따라간 정규 제목.
    article_title: str
    article_url: str
    #: 읽은 개정본. 없으면 주장하지 않는다.
    revision_id: int | None
    #: 첫머리 문단 평문 — 출처 표시와 요약의 원문.
    lead_text: str
    #: `lead_text`의 sha256 — 요약을 다시 만들지 정한다.
    lead_hash: str
    summary_ko: str | None = None
    #: 요약을 만든 모델 이름. 요약이 없으면 `None`.
    summary_model: str | None = None
    #: 저장된 행에서만 채워진다(수집 중에는 `None`).
    fetched_at: datetime | None = None
