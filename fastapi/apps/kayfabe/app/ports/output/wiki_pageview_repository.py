"""선수 위키 조회수 저장 포트."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Mapping
from datetime import date


class WikiPageviewRepository(ABC):
    @abstractmethod
    async def list_wrestler_names(self) -> list[str]:
        """`wrestlers.name` 전체."""
        ...

    @abstractmethod
    async def latest_day(self, article_title: str) -> date | None:
        """이미 받아 둔 마지막 날 — 다음 수집은 그 다음 날부터다."""
        ...

    @abstractmethod
    async def upsert(
        self, wrestler_name: str, article_title: str, views: Mapping[date, int]
    ) -> int:
        """같은 `(문서, 날)`은 덮어쓴다. 쓴 행 수를 돌려준다."""
        ...
