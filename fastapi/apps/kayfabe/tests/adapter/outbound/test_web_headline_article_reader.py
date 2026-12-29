"""기사 원문 읽기 — 본문 고르기와 관문 셋(허용 매체·robots·응답). 네트워크 없음."""

from __future__ import annotations

import pytest

from kayfabe.adapter.outbound.collectors.web_headline_article_reader import (
    WebHeadlineArticleReader,
    extract_article_text,
    feed_hosts,
)
from ontology.app.dtos.crawler_dto import FetchedPage

BODY = "Penta and Je'Von Evans defended the titles against Cruz Montana. " * 20


def _page(inner: str) -> str:
    return (
        "<html><body><nav><a>Home</a><a>News</a></nav>"
        "<header>Ticker: unrelated story</header>"
        f"{inner}"
        "<aside><article><p>Related: other story</p></article></aside>"
        "<footer>© 2026</footer><script>var x=1;</script></body></html>"
    )


def test_prefers_entry_content_over_card_articles() -> None:
    html = _page(
        "<article><h3>Card title</h3></article>"
        f'<div class="entry-content"><p>{BODY}</p><p>Fatu returned.</p></div>'
    )
    text = extract_article_text(html)
    assert text.startswith("Penta and Je'Von Evans")
    assert "Fatu returned." in text
    assert "Ticker" not in text and "Home" not in text and "Related" not in text


def test_uses_largest_article_when_no_entry_content() -> None:
    html = _page(f"<article><p>short</p></article><article><p>{BODY}</p></article>")
    assert extract_article_text(html).startswith("Penta and Je'Von Evans")


def test_falls_back_to_main() -> None:
    html = _page(f"<main><p>{BODY}</p></main>")
    assert extract_article_text(html).startswith("Penta")


def test_feed_hosts_cover_both_www_forms() -> None:
    hosts = feed_hosts(("https://www.wrestlingheadlines.com/feed/",))
    assert hosts == {"wrestlingheadlines.com", "www.wrestlingheadlines.com"}


class _Robots:
    def __init__(self, allowed: bool = True) -> None:
        self.allowed = allowed
        self.calls: list[str] = []

    async def is_allowed(self, url: str) -> bool:
        self.calls.append(url)
        return self.allowed


class _Fetcher:
    def __init__(self, status: int = 200, error: Exception | None = None) -> None:
        self.status = status
        self.error = error
        self.calls: list[str] = []

    async def fetch(self, url: str) -> FetchedPage:
        self.calls.append(url)
        if self.error is not None:
            raise self.error
        return FetchedPage(
            url=url,
            status_code=self.status,
            html=_page(f"<article><p>{BODY}</p></article>"),
            fetched_at="2026-12-29T00:00:00+00:00",
        )


def _reader(robots: _Robots, fetcher: _Fetcher) -> WebHeadlineArticleReader:
    return WebHeadlineArticleReader(
        allowed_hosts=frozenset({"www.pwtorch.com"}),
        robots=robots,  # type: ignore[arg-type]
        fetcher=fetcher,  # type: ignore[arg-type]
    )


URL = "https://www.pwtorch.com/site/2026/12/28/raw-results/"


@pytest.mark.asyncio
async def test_reads_allowed_article() -> None:
    text = await _reader(_Robots(), _Fetcher()).read(URL)
    assert text is not None and text.startswith("Penta")


@pytest.mark.asyncio
async def test_other_host_is_never_requested() -> None:
    robots, fetcher = _Robots(), _Fetcher()
    assert await _reader(robots, fetcher).read("http://127.0.0.1/admin") is None
    assert robots.calls == [] and fetcher.calls == []


@pytest.mark.asyncio
async def test_robots_disallow_skips_fetch() -> None:
    fetcher = _Fetcher()
    assert await _reader(_Robots(allowed=False), fetcher).read(URL) is None
    assert fetcher.calls == []


@pytest.mark.asyncio
async def test_non_200_and_network_error_are_none() -> None:
    assert await _reader(_Robots(), _Fetcher(status=403)).read(URL) is None
    assert (
        await _reader(_Robots(), _Fetcher(error=TimeoutError("slow"))).read(URL) is None
    )
