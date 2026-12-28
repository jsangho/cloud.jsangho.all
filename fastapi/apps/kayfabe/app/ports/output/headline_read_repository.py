"""헤드라인 읽기 포트 — `/news` 화면."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date

from kayfabe.domain.services.riser_reasons import Headline


@dataclass(frozen=True)
class HeadlineQuery:
    #: `weekly` · `ple` · `news`, 비우면 셋 다(분류 안 된 제목은 언제나 빠진다).
    category: str | None = None
    #: 쇼·대회 이름(`SmackDown`, `Wrestlepalooza`).
    show: str | None = None
    #: 제목에 이 이름이 온전한 낱말로 있는 것만.
    name: str | None = None
    #: 발행일(UTC) 양 끝 포함.
    start: date | None = None
    end: date | None = None
    limit: int = 30
    offset: int = 0


class HeadlineReadRepository(ABC):
    @abstractmethod
    async def search(self, query: HeadlineQuery) -> tuple[list[Headline], int]:
        """최신순 한 쪽과 조건에 맞는 전체 수."""
        ...
