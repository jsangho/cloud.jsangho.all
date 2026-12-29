"""기사 요약 엔드포인트 — 경로·camelCase 응답·404/502 매핑."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.testclient import TestClient

from kayfabe.adapter.inbound.api.v1.headlines_router import headlines_router
from kayfabe.app.dtos.headline_summary_dto import HeadlineSummaryResponse
from kayfabe.app.ports.input.headline_summary_use_case import (
    HeadlineNotFoundError,
    HeadlineSummaryUnavailableError,
)
from kayfabe.dependencies.headline_summary_provider import (
    get_headline_summary_use_case,
)

PATH = "/api/data-center/headlines/summary"
URL = "https://www.pwtorch.com/site/2026/12/28/raw-results/"


class _UseCase:
    def __init__(self, error: Exception | None = None) -> None:
        self.error = error

    async def summarize(self, url: str) -> HeadlineSummaryResponse:
        if self.error is not None:
            raise self.error
        return HeadlineSummaryResponse(
            url=url,
            title="WWE RAW RESULTS (12/28)",
            title_ko=None,
            source="www.pwtorch.com",
            summary_ko="- 가\n- 나",
            generated_at="2026-12-29T03:00:00+00:00",
        )


def _client(use_case: _UseCase) -> TestClient:
    app = FastAPI()
    app.include_router(headlines_router, prefix="/api")
    app.dependency_overrides[get_headline_summary_use_case] = lambda: use_case
    return TestClient(app)


def test_ok_shape_is_camel_case() -> None:
    res = _client(_UseCase()).get(PATH, params={"url": URL})
    assert res.status_code == 200
    assert res.json() == {
        "url": URL,
        "title": "WWE RAW RESULTS (12/28)",
        "titleKo": None,
        "source": "www.pwtorch.com",
        "summaryKo": "- 가\n- 나",
        "generatedAt": "2026-12-29T03:00:00+00:00",
    }


def test_not_found_is_404() -> None:
    res = _client(_UseCase(HeadlineNotFoundError(URL))).get(PATH, params={"url": URL})
    assert res.status_code == 404


def test_unavailable_is_502_with_message() -> None:
    error = HeadlineSummaryUnavailableError("원문을 가져오지 못했습니다.")
    res = _client(_UseCase(error)).get(PATH, params={"url": URL})
    assert res.status_code == 502
    assert res.json()["detail"] == "원문을 가져오지 못했습니다."


def test_url_is_required() -> None:
    assert _client(_UseCase()).get(PATH).status_code == 422
