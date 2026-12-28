"""헤드라인 적재 포트 — 수집 스크립트가 쓴다."""

from __future__ import annotations

from abc import ABC, abstractmethod

from kayfabe.domain.services.riser_reasons import Headline


class WrestlingHeadlineRepository(ABC):
    @abstractmethod
    async def known_names(self) -> dict[str, str | None]:
        """명부 이름(선수·비선수) → 한글 표기(없으면 `None`). 분류와 번역 용어집에 쓴다."""
        ...

    @abstractmethod
    async def add_new(self, headlines: list[Headline]) -> int:
        """처음 보는 `url`만 넣고 넣은 수를 돌려준다. 커밋은 호출자가 한다."""
        ...

    @abstractmethod
    async def fill_body_names(self, headlines: list[Headline]) -> int:
        """이미 있는 행 중 `body_names` 가 NULL인 것을 채우고 채운 수를 돌려준다."""
        ...

    @abstractmethod
    async def pending_translations(self, limit: int) -> list[tuple[int, str]]:
        """화면에 낼(분류된) 제목 중 아직 번역이 없는 것 — 최신순 `(id, 원문)`."""
        ...

    @abstractmethod
    async def save_translations(self, translations: dict[int, str]) -> None: ...
