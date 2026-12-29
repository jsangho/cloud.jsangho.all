"""선수 위키 프로필 **읽기** 포트 — 화면이 쓴다.

적재 포트와 나눈 이유는 `title_reign_read_repository`와 같다 — 읽는 쪽이 명부
목록이나 저장 메서드를 알 필요가 없다.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from kayfabe.domain.entities.wrestler_wiki_profile import WrestlerWikiProfile


class WrestlerWikiProfileReadRepository(ABC):
    @abstractmethod
    async def find(self, wrestler_name: str) -> WrestlerWikiProfile | None:
        """`wrestlers.name` 기준. 없으면 `None`."""
        ...
