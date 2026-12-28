"""대회 관중 수·경기 시간 저장 포트."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Mapping
from dataclasses import dataclass

from kayfabe.domain.services.wiki_result_pairing import MatchCandidate


@dataclass(frozen=True)
class EventFactsTarget:
    """채울 대상인 끝난 대회 하나와 그 경기들."""

    slug: str
    attendance: int | None
    candidates: tuple[MatchCandidate, ...]
    #: `match_key` → 지금 들어 있는 시간(초). 비어 있으면 키가 없다.
    durations: Mapping[str, int]


@dataclass(frozen=True)
class EventFactsChange:
    slug: str
    attendance: int | None
    #: 이번에 새로 쓰거나 바뀐 경기 시간만.
    durations: Mapping[str, int]


class EventFactsRepository(ABC):
    @abstractmethod
    async def list_finished(
        self, event_slug: str | None = None
    ) -> list[EventFactsTarget]:
        """끝난 대회(`status='finished'`)와 그 경기. 슬러그를 주면 그 대회만."""
        ...

    @abstractmethod
    async def save(self, change: EventFactsChange) -> None:
        """값이 있는 칸만 쓴다 — `None`으로 기존 값을 지우지 않는다."""
        ...
