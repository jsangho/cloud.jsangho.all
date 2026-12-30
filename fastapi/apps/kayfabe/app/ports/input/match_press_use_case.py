"""경기별 대회 전 보도 입력 포트."""

from __future__ import annotations

from abc import ABC, abstractmethod

from kayfabe.app.dtos.match_press_dto import EventPressResponse


class MatchPressUseCase(ABC):
    @abstractmethod
    async def get_event_press(self, event_slug: str) -> EventPressResponse | None:
        """대회가 없으면 `None`. 붙은 기사가 없는 경기는 목록에서 빠진다."""
        ...
