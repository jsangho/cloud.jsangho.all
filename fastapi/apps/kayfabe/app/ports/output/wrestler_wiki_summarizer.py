"""선수 위키 첫머리 → 한국어 요약 포트."""

from __future__ import annotations

from abc import ABC, abstractmethod


class WrestlerWikiSummarizer(ABC):
    @property
    @abstractmethod
    def model_name(self) -> str:
        """저장할 때 남기는 모델 이름."""
        ...

    @abstractmethod
    async def summarize(self, wrestler_name: str, lead_text: str) -> str | None:
        """3~4문장 한국어 평문. 못 만들었으면 `None`."""
        ...
