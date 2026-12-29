"""기사 요약 유스케이스 — 위클리·PLE 리포트 기사를 한국어로 요약해 준다.

전문 번역은 하지 않는다(사용자 결정 · 2026-12-29). 원문을 읽어 요약을 만들고 **요약만**
저장한다 — 본문은 이 함수 안에서만 살다가 버려진다. 두 번째 요청부터는 저장본을 준다.
"""

from __future__ import annotations

import logging

from kayfabe.app.dtos.headline_summary_dto import HeadlineSummaryResponse
from kayfabe.app.ports.input.headline_summary_use_case import (
    HeadlineNotFoundError,
    HeadlineSummaryUnavailableError,
    HeadlineSummaryUseCase,
)
from kayfabe.app.ports.output.headline_article_reader import HeadlineArticleReader
from kayfabe.app.ports.output.headline_summarizer import HeadlineSummarizer
from kayfabe.app.ports.output.headline_summary_repository import (
    HeadlineSummaryRepository,
    StoredHeadlineSummary,
)
from kayfabe.domain.services.riser_reasons import Headline

logger = logging.getLogger("uvicorn.error")

#: 요약해 주는 분류 — 경기 결과가 담긴 리포트만. 일반 뉴스는 짧아 요약할 거리가 없다.
SUMMARIZABLE_CATEGORIES = frozenset({"weekly", "ple"})


class HeadlineSummaryInteractor(HeadlineSummaryUseCase):
    def __init__(
        self,
        *,
        repository: HeadlineSummaryRepository,
        reader: HeadlineArticleReader,
        summarizer: HeadlineSummarizer | None,
    ) -> None:
        self._repository = repository
        self._reader = reader
        #: 모델 키가 없으면 `None` — 저장본은 주고, 새로 만들 일만 실패한다.
        self._summarizer = summarizer

    async def summarize(self, url: str) -> HeadlineSummaryResponse:
        headline = await self._repository.find_headline(url)
        if headline is None or headline.category not in SUMMARIZABLE_CATEGORIES:
            raise HeadlineNotFoundError(url)

        stored = await self._repository.find_summary(url)
        if stored is None:
            stored = await self._generate(headline)
        return HeadlineSummaryResponse(
            url=headline.url,
            title=headline.title,
            title_ko=headline.title_ko,
            source=headline.source,
            summary_ko=stored.summary_ko,
            generated_at=stored.created_at.isoformat(),
        )

    async def _generate(self, headline: Headline) -> StoredHeadlineSummary:
        if self._summarizer is None:
            logger.warning(
                "[HeadlineSummaryInteractor] 요약 모델 없음 | %s", headline.url
            )
            raise HeadlineSummaryUnavailableError("지금은 요약을 만들 수 없습니다.")

        text = await self._reader.read(headline.url)
        if not text:
            raise HeadlineSummaryUnavailableError("원문을 가져오지 못했습니다.")

        summary = await self._summarizer.summarize(headline.title, text)
        if not summary:
            raise HeadlineSummaryUnavailableError("요약을 만들지 못했습니다.")

        logger.info(
            "[HeadlineSummaryInteractor] 요약 생성 | url=%s chars=%d",
            headline.url,
            len(summary),
        )
        return await self._repository.save_summary(
            headline.url, summary, self._summarizer.model_name
        )
