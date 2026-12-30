"""경기별 대회 전 보도 **읽기** 포트."""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date

from kayfabe.domain.services.match_press import CorpusDocument, MatchCard


class MatchPressReadRepository(ABC):
    @abstractmethod
    async def event_cards(self, event_slug: str) -> tuple[date, list[MatchCard]] | None:
        """대회 시작일과 경기 카드(정렬 순). 대회가 없거나 날짜가 없으면 `None`."""
        ...

    @abstractmethod
    async def corpus_documents(self, before: date) -> list[CorpusDocument]:
        """`before` 전에 수집된 코퍼스 문서 — 주소마다 하나, 가장 이른 수집 시각."""
        ...
