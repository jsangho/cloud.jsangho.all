"""기사 요약 포트 — 영어 원문을 한국어 요약으로."""

from __future__ import annotations

from abc import ABC, abstractmethod


class HeadlineSummarizer(ABC):
    @property
    @abstractmethod
    def model_name(self) -> str:
        """저장할 때 남기는 모델 이름."""
        ...

    @abstractmethod
    async def summarize(self, title: str, text: str) -> str | None:
        """평문 한국어 요약(줄마다 `- `). 못 만들었으면 `None`."""
        ...
