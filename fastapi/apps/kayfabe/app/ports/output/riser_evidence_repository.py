"""급상승 근거를 읽는 포트 — 그 주의 타이틀 변동·PLE 출전·헤드라인."""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date

from kayfabe.domain.services.riser_reasons import Headline, PleAppearance, TitleChange


class RiserEvidenceRepository(ABC):
    @abstractmethod
    async def title_changes_between(self, start: date, end: date) -> list[TitleChange]:
        """`won_on`이 창 안인 재위와, 그 재위가 끝낸 직전 보유자(양 끝 포함)."""
        ...

    @abstractmethod
    async def ple_appearances_between(
        self, start: date, end: date
    ) -> list[PleAppearance]:
        """창 안에 열린 PLE의 경기마다 한 행 — 카드에 적힌 이름과 승자."""
        ...

    @abstractmethod
    async def name_aliases(self) -> dict[str, tuple[str, ...]]:
        """`name` → 지금 활동명들(가면 기믹 등). 없는 선수는 빠진다."""
        ...

    @abstractmethod
    async def headlines_between(self, start: date, end: date) -> list[Headline]:
        """발행일(UTC)이 창 안인 헤드라인(양 끝 포함)."""
        ...
