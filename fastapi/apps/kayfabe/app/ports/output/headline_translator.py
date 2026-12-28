"""헤드라인 번역 포트 — 영어 제목을 한국어로."""

from __future__ import annotations

from abc import ABC, abstractmethod


class HeadlineTranslator(ABC):
    @abstractmethod
    async def translate(self, titles: list[str]) -> list[str | None]:
        """같은 길이·같은 순서로 돌려준다. 못 옮긴 자리는 `None`(원문을 그대로 쓴다)."""
        ...
