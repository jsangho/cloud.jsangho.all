"""역대 PLE 결과 **적재** 포트 — `sync_ple_career_results.py`가 쓴다."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class CareerResultRow:
    match_key: str
    #: 선수 위키 문서 정규 제목.
    article_title: str
    #: `win` · `loss` · `draw`.
    outcome: str


class PleCareerResultRepository(ABC):
    @abstractmethod
    async def stored_events(self) -> set[str]:
        """이미 행이 있는 대회 문서 제목들."""
        ...

    @abstractmethod
    async def replace_event(
        self,
        event_title: str,
        event_year: int,
        revision_id: int | None,
        rows: Sequence[CareerResultRow],
    ) -> int:
        """그 대회의 행을 지우고 `rows`로 바꾼다. 넣은 행 수를 돌려준다."""
        ...
