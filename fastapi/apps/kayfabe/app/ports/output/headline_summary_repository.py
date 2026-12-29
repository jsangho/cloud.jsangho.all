"""기사 요약 저장 포트 — 헤드라인 조회와 요약 캐시."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime

from kayfabe.domain.services.riser_reasons import Headline


@dataclass(frozen=True)
class StoredHeadlineSummary:
    summary_ko: str
    model: str
    created_at: datetime


class HeadlineSummaryRepository(ABC):
    @abstractmethod
    async def find_headline(self, url: str) -> Headline | None:
        """`wrestling_headlines` 에서 이 주소의 행. 없으면 `None`."""
        ...

    @abstractmethod
    async def find_summary(self, url: str) -> StoredHeadlineSummary | None: ...

    @abstractmethod
    async def save_summary(
        self, url: str, summary_ko: str, model: str
    ) -> StoredHeadlineSummary:
        """저장하고 저장된 값을 돌려준다. 같은 주소가 먼저 들어가 있으면 그쪽을 돌려준다.

        커밋은 요청 세션(`get_db`)이 끝날 때 한다.
        """
        ...
