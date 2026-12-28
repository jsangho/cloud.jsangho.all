"""헤드라인 적재 포트 — 수집 스크립트가 쓴다."""

from __future__ import annotations

from abc import ABC, abstractmethod

from kayfabe.domain.services.riser_reasons import Headline


class WrestlingHeadlineRepository(ABC):
    @abstractmethod
    async def add_new(self, headlines: list[Headline]) -> int:
        """처음 보는 `url`만 넣고 넣은 수를 돌려준다. 커밋은 호출자가 한다."""
        ...
