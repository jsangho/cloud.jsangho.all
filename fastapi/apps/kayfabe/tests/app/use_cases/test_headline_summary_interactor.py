"""기사 요약 유스케이스 — 가짜 포트만 쓴다(네트워크·DB 없음)."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest

from kayfabe.app.ports.input.headline_summary_use_case import (
    HeadlineNotFoundError,
    HeadlineSummaryUnavailableError,
)
from kayfabe.app.ports.output.headline_article_reader import HeadlineArticleReader
from kayfabe.app.ports.output.headline_summarizer import HeadlineSummarizer
from kayfabe.app.ports.output.headline_summary_repository import (
    HeadlineSummaryRepository,
    StoredHeadlineSummary,
)
from kayfabe.app.use_cases.headline_summary_interactor import (
    HeadlineSummaryInteractor,
)
from kayfabe.domain.services.riser_reasons import Headline

URL = "https://www.pwtorch.com/site/2026/12/28/wwe-raw-results/"
NOW = datetime(2026, 12, 29, 3, 0, tzinfo=UTC)
SUMMARY = "- 946이 World Tag Team Championship을 따냈다\n- Jacob Fatu가 돌아왔다"


def _headline(category: str | None = "weekly") -> Headline:
    return Headline(
        source="www.pwtorch.com",
        title="WWE RAW RESULTS (12/28)",
        url=URL,
        published_at=NOW,
        title_ko="WWE RAW 결과 (12/28)",
        category=category,
        show="Raw",
    )


class _Repo(HeadlineSummaryRepository):
    def __init__(
        self,
        headline: Headline | None,
        stored: StoredHeadlineSummary | None = None,
    ) -> None:
        self.headline = headline
        self.stored = stored
        self.saved: list[tuple[str, str, str]] = []

    async def find_headline(self, url: str) -> Headline | None:
        return self.headline if self.headline and self.headline.url == url else None

    async def find_summary(self, url: str) -> StoredHeadlineSummary | None:
        return self.stored

    async def save_summary(
        self, url: str, summary_ko: str, model: str
    ) -> StoredHeadlineSummary:
        self.saved.append((url, summary_ko, model))
        self.stored = StoredHeadlineSummary(summary_ko, model, NOW)
        return self.stored


class _Reader(HeadlineArticleReader):
    def __init__(self, text: str | None = "Penta vs. Montana ...") -> None:
        self.text = text
        self.calls: list[str] = []

    async def read(self, url: str) -> str | None:
        self.calls.append(url)
        return self.text


class _Summarizer(HeadlineSummarizer):
    def __init__(self, result: str | None = SUMMARY) -> None:
        self.result = result
        self.calls: list[tuple[str, str]] = []

    @property
    def model_name(self) -> str:
        return "fake-model"

    async def summarize(self, title: str, text: str) -> str | None:
        self.calls.append((title, text))
        return self.result


def _interactor(
    repo: _Repo,
    reader: _Reader | None = None,
    summarizer: _Summarizer | None = None,
) -> HeadlineSummaryInteractor:
    return HeadlineSummaryInteractor(
        repository=repo, reader=reader or _Reader(), summarizer=summarizer
    )


@pytest.mark.asyncio
async def test_cache_hit_skips_reader_and_model() -> None:
    repo = _Repo(_headline(), StoredHeadlineSummary("- 저장본\n- 둘째 줄", "m", NOW))
    reader, summarizer = _Reader(), _Summarizer()

    out = await _interactor(repo, reader, summarizer).summarize(URL)

    assert out.summary_ko == "- 저장본\n- 둘째 줄"
    assert out.generated_at == NOW.isoformat()
    assert out.title_ko == "WWE RAW 결과 (12/28)"
    assert out.source == "www.pwtorch.com"
    assert reader.calls == [] and summarizer.calls == [] and repo.saved == []


@pytest.mark.asyncio
async def test_cache_hit_works_without_model_key() -> None:
    repo = _Repo(_headline("ple"), StoredHeadlineSummary("- 가\n- 나", "m", NOW))
    out = await _interactor(repo, summarizer=None).summarize(URL)
    assert out.summary_ko == "- 가\n- 나"


@pytest.mark.asyncio
async def test_miss_generates_and_saves() -> None:
    repo, reader, summarizer = _Repo(_headline()), _Reader(), _Summarizer()

    out = await _interactor(repo, reader, summarizer).summarize(URL)

    assert out.summary_ko == SUMMARY
    assert reader.calls == [URL]
    assert summarizer.calls == [("WWE RAW RESULTS (12/28)", "Penta vs. Montana ...")]
    assert repo.saved == [(URL, SUMMARY, "fake-model")]


@pytest.mark.asyncio
async def test_unknown_url_is_404_and_never_fetched() -> None:
    reader = _Reader()
    with pytest.raises(HeadlineNotFoundError):
        await _interactor(_Repo(None), reader, _Summarizer()).summarize(
            "http://169.254.169.254/latest/meta-data/"
        )
    assert reader.calls == []


@pytest.mark.parametrize("category", ["news", None])
@pytest.mark.asyncio
async def test_non_report_category_is_404(category: str | None) -> None:
    reader = _Reader()
    with pytest.raises(HeadlineNotFoundError):
        await _interactor(_Repo(_headline(category)), reader, _Summarizer()).summarize(
            URL
        )
    assert reader.calls == []


@pytest.mark.asyncio
async def test_unreadable_article_is_unavailable() -> None:
    repo, summarizer = _Repo(_headline()), _Summarizer()
    with pytest.raises(HeadlineSummaryUnavailableError, match="원문"):
        await _interactor(repo, _Reader(None), summarizer).summarize(URL)
    assert summarizer.calls == [] and repo.saved == []


@pytest.mark.asyncio
async def test_failed_summary_is_unavailable_and_not_saved() -> None:
    repo = _Repo(_headline())
    with pytest.raises(HeadlineSummaryUnavailableError, match="요약"):
        await _interactor(repo, _Reader(), _Summarizer(None)).summarize(URL)
    assert repo.saved == []


@pytest.mark.asyncio
async def test_missing_model_key_is_unavailable() -> None:
    reader = _Reader()
    with pytest.raises(HeadlineSummaryUnavailableError):
        await _interactor(_Repo(_headline()), reader, None).summarize(URL)
    assert reader.calls == []
