"""선수 한 명의 영어 위키백과 프로필 — 수집 스크립트가 쓰고 데이터 센터가 읽는다.

**위키에 적힌 것만 담는다.** 정보 상자에서 깔끔히 읽히지 않은 칸은 비어 있다
(`wrestler_wiki_profile_parser`). 요약(`summary_ko`)은 `lead_text`를 모델이 줄인
것이고, 그 원문이 바뀌면 다시 만들거나 비운다 — 다른 판의 원문으로 만든 요약을
새 원문 옆에 두지 않는다.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class WrestlerWikiProfile:
    #: `wrestlers.name` — 화면이 찾는 열쇠.
    wrestler_name: str
    #: 리다이렉트를 따라간 정규 제목(`Penta (wrestler)` → `Pentagón Jr.`).
    article_title: str
    article_url: str
    #: 읽은 개정본. 없으면 주장하지 않는다.
    revision_id: int | None
    ring_names: tuple[str, ...]
    debut: str | None
    retired: str | None
    #: 첫머리 문단 평문 — 출처 표시와 요약의 원문.
    lead_text: str
    #: `lead_text`의 sha256 — 요약을 다시 만들지 정한다.
    lead_hash: str
    summary_ko: str | None = None
    #: 요약을 만든 모델 이름. 요약이 없으면 `None`.
    summary_model: str | None = None
    #: 저장된 행에서만 채워진다(수집 중에는 `None`).
    fetched_at: datetime | None = None
