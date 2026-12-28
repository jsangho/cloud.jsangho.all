"""벨트별 역대 재위 저장 포트."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date

from kayfabe.app.services.wiki_title_history import TitleHistory


@dataclass(frozen=True)
class BoardBelt:
    """지금 보드의 한 벨트 — 이력과 대조할 기준이다."""

    belt_name: str
    #: 보드의 획득일(공석이면 공석이 된 날). 날짜 꼴이 아니면 `None`.
    won_on: date | None
    #: 챔피언 이름들과 팀 이름. 공석이면 빈 튜플.
    names: tuple[str, ...]


class TitleReignRepository(ABC):
    @abstractmethod
    async def list_board_belts(self) -> list[BoardBelt]: ...

    @abstractmethod
    async def count_rows(self, belt_name: str) -> int:
        """지금 저장된 행 수 — 보고용."""
        ...

    @abstractmethod
    async def replace(self, history: TitleHistory) -> None:
        """그 벨트의 행을 지우고 이력으로 다시 채운다(같은 트랜잭션)."""
        ...
