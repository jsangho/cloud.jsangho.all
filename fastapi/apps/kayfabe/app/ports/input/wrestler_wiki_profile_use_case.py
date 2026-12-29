"""선수 위키 프로필 입력 포트."""

from __future__ import annotations

from abc import ABC, abstractmethod

from kayfabe.app.dtos.wrestler_wiki_profile_dto import WrestlerWikiProfileResponse


class WrestlerWikiProfileUseCase(ABC):
    @abstractmethod
    async def get_profile(
        self, wrestler_name: str
    ) -> WrestlerWikiProfileResponse | None:
        """수집된 프로필. 없으면 `None`."""
        ...
