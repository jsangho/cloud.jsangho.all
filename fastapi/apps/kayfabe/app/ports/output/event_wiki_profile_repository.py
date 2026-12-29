"""대회 위키 첫머리 **적재** 포트 — 수집 스크립트가 쓴다."""

from __future__ import annotations

from abc import ABC, abstractmethod

from kayfabe.domain.entities.event_wiki_profile import EventWikiProfile


class EventWikiProfileRepository(ABC):
    @abstractmethod
    async def list_event_slugs(self) -> list[str]:
        """`ple_events.slug` 전체(시작일 순)."""
        ...

    @abstractmethod
    async def find(self, event_slug: str) -> EventWikiProfile | None:
        """저장된 첫머리. 없으면 `None`."""
        ...

    @abstractmethod
    async def upsert(self, profile: EventWikiProfile) -> None:
        """같은 슬러그면 덮어쓰고 `fetched_at`을 지금으로 바꾼다."""
        ...
