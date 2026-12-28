"""헤드라인 입력 포트 — `/news` 화면."""

from __future__ import annotations

from abc import ABC, abstractmethod

from kayfabe.app.dtos.wiki_pageviews_dto import HeadlinePageResponse
from kayfabe.app.ports.output.headline_read_repository import HeadlineQuery


class HeadlinesUseCase(ABC):
    @abstractmethod
    async def search(self, query: HeadlineQuery) -> HeadlinePageResponse: ...
