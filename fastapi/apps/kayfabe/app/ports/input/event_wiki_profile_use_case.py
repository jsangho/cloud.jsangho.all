"""대회 위키 첫머리 입력 포트."""

from __future__ import annotations

from abc import ABC, abstractmethod

from kayfabe.app.dtos.event_wiki_profile_dto import EventWikiProfileResponse


class EventWikiProfileUseCase(ABC):
    @abstractmethod
    async def get_profile(self, event_slug: str) -> EventWikiProfileResponse | None:
        """수집된 첫머리. 없으면 `None`."""
        ...
