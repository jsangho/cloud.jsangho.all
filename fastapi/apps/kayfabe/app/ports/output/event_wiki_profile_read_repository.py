"""대회 위키 첫머리 **읽기** 포트 — 화면이 쓴다.

적재 포트와 나눈 이유는 선수판(`wrestler_wiki_profile_read_repository`)과 같다 —
읽는 쪽이 대회 목록이나 저장 메서드를 알 필요가 없다.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from kayfabe.domain.entities.event_wiki_profile import EventWikiProfile


class EventWikiProfileReadRepository(ABC):
    @abstractmethod
    async def find(self, event_slug: str) -> EventWikiProfile | None:
        """`ple_events.slug` 기준. 없으면 `None`."""
        ...
