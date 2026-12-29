"""선수 위키 프로필 **적재** 포트 — 수집 스크립트가 쓴다."""

from __future__ import annotations

from abc import ABC, abstractmethod

from kayfabe.domain.entities.wrestler_wiki_profile import WrestlerWikiProfile


class WrestlerWikiProfileRepository(ABC):
    @abstractmethod
    async def list_wrestler_names(self) -> list[str]:
        """`wrestlers.name` 전체."""
        ...

    @abstractmethod
    async def find(self, wrestler_name: str) -> WrestlerWikiProfile | None:
        """저장된 프로필. 없으면 `None`."""
        ...

    @abstractmethod
    async def upsert(self, profile: WrestlerWikiProfile) -> None:
        """같은 선수 이름이면 덮어쓰고 `fetched_at`을 지금으로 바꾼다."""
        ...
