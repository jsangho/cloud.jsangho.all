"""헤드라인 적재 포트 — 수집 스크립트가 쓴다."""

from __future__ import annotations

from abc import ABC, abstractmethod

from kayfabe.domain.services.riser_reasons import Headline


class WrestlingHeadlineRepository(ABC):
    @abstractmethod
    async def list_known_names(self) -> list[str]:
        """분류에 쓸 이름 — 명부 선수와 비선수(해설·임원)."""
        ...

    @abstractmethod
    async def add_new(self, headlines: list[Headline]) -> int:
        """처음 보는 `url`만 넣고 넣은 수를 돌려준다. 커밋은 호출자가 한다."""
        ...

    @abstractmethod
    async def pending_translations(self, limit: int) -> list[tuple[int, str]]:
        """화면에 낼(분류된) 제목 중 아직 번역이 없는 것 — 최신순 `(id, 원문)`."""
        ...

    @abstractmethod
    async def save_translations(self, translations: dict[int, str]) -> None: ...
