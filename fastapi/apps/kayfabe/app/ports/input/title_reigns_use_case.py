"""벨트별 역대 재위 입력 포트."""

from __future__ import annotations

from abc import ABC, abstractmethod

from kayfabe.app.dtos.title_reigns_dto import BeltReignsResponse


class TitleReignsUseCase(ABC):
    @abstractmethod
    async def get_belt_reigns(self, belt_name: str) -> BeltReignsResponse:
        """`belt_name`은 보드가 부르는 이름이다. 행이 없으면 빈 `reigns`를 준다."""
        ...
