"""기사 원문 읽기 포트 — 요약 재료가 되는 본문 글자.

본문은 요약을 만드는 동안만 들고 있다가 버린다(저장하지 않는다).
"""

from __future__ import annotations

from abc import ABC, abstractmethod


class HeadlineArticleReader(ABC):
    @abstractmethod
    async def read(self, url: str) -> str | None:
        """본문 글자. 읽지 않기로 했거나 못 읽었으면 `None`.

        `None` 인 경우: 허용 매체 밖 · robots.txt 금지 · 응답이 200이 아님 · 네트워크
        실패 · 본문이 비었음.
        """
        ...
