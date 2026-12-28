"""벨트별 역대 재위 **읽기** 포트 — 화면이 쓴다.

적재 포트(`TitleReignRepository`)와 나눈 이유는 쓰는 쪽이 다르기 때문이다. 동기화
스크립트의 가짜가 읽기 메서드까지 구현할 필요가 없다.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

from kayfabe.domain.services.title_reign_summary import TitleReignEntry


@dataclass(frozen=True)
class BeltReignRows:
    #: 위키 문서 제목과 판본 — 화면이 출처로 적는다.
    source_title: str
    source_revision: str | None
    #: 문서 순서(`sort_order` 오름차순).
    entries: list[TitleReignEntry]


class TitleReignReadRepository(ABC):
    @abstractmethod
    async def list_by_belt(self, belt_name: str) -> BeltReignRows | None:
        """그 벨트의 행. 한 행도 없으면 `None` — 빈 이력과 "모른다"를 섞지 않는다."""
        ...
