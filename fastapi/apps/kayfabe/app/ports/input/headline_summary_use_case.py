"""기사 요약 입력 포트 — 위클리·PLE 리포트 기사를 누르면 뜨는 팝업."""

from __future__ import annotations

from abc import ABC, abstractmethod

from kayfabe.app.dtos.headline_summary_dto import HeadlineSummaryResponse


class HeadlineNotFoundError(Exception):
    """수집한 헤드라인 표에 없거나 위클리·PLE 리포트가 아닌 주소다.

    **표에 있는 주소만 가져온다** — 아무 주소나 서버가 가져가게 두면 SSRF다.
    """


class HeadlineSummaryUnavailableError(Exception):
    """원문을 못 가져왔거나(robots 금지·차단·시간 초과) 요약을 못 만들었다.

    메시지는 화면에 그대로 낼 수 있는 짧은 한국어 문장이다.
    """


class HeadlineSummaryUseCase(ABC):
    @abstractmethod
    async def summarize(self, url: str) -> HeadlineSummaryResponse:
        """저장된 요약이 있으면 그대로, 없으면 원문을 읽어 만들고 저장한다.

        `HeadlineNotFoundError` · `HeadlineSummaryUnavailableError` 를 던진다.
        """
        ...
