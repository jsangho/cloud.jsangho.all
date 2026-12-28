"""위키 조회수 유스케이스 — 가짜 포트만 쓴다."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from kayfabe.app.ports.output.wiki_pageview_read_repository import (
    WikiPageviewReadRepository,
)
from kayfabe.app.use_cases.wiki_pageviews_interactor import WikiPageviewsInteractor
from kayfabe.domain.services.pageview_trend import WeekTotal

LATEST = date(2026, 12, 27)


class _FakeRepo(WikiPageviewReadRepository):
    def __init__(self, views: dict[str, dict[date, int]]) -> None:
        self._views = views

    async def latest_collected_day(self) -> date | None:
        days = [d for per in self._views.values() for d in per]
        return max(days) if days else None

    async def daily_views(
        self, wrestler_name: str, start: date, end: date
    ) -> list[tuple[date, int]]:
        per = self._views.get(wrestler_name, {})
        return sorted((d, v) for d, v in per.items() if start <= d <= end)

    async def totals_between(self, start: date, end: date) -> dict[str, WeekTotal]:
        out: dict[str, WeekTotal] = {}
        for name, per in self._views.items():
            inside = [v for d, v in per.items() if start <= d <= end]
            if inside:
                out[name] = WeekTotal(views=sum(inside), days=len(inside))
        return out

    async def article_titles(self, wrestler_names: list[str]) -> dict[str, str]:
        return {n: f"{n} (wrestler)" for n in wrestler_names if n in self._views}


def _series(per_day_prev: int, per_day_now: int) -> dict[date, int]:
    out: dict[date, int] = {}
    for i in range(14):
        day = LATEST - timedelta(days=i)
        out[day] = per_day_now if i < 7 else per_day_prev
    return out


@pytest.mark.asyncio
async def test_wrestler_series_and_week_total() -> None:
    repo = _FakeRepo({"A": _series(100, 300), "B": {LATEST - timedelta(days=200): 5}})
    interactor = WikiPageviewsInteractor(repository=repo)
    result = await interactor.get_wrestler_pageviews("A", days=90)
    assert result is not None
    assert result.end == "2026-12-27"
    assert result.start == (LATEST - timedelta(days=89)).isoformat()
    assert len(result.points) == 14
    assert result.week_total == 2100
    assert result.week_days == 7
    # 창 밖에만 기록이 있으면 없는 것으로 본다.
    assert await interactor.get_wrestler_pageviews("B") is None
    assert await interactor.get_wrestler_pageviews("Nobody") is None


@pytest.mark.asyncio
async def test_risers_use_baseline_and_report_denominator() -> None:
    repo = _FakeRepo(
        {
            "Riser": _series(200, 600),  # 지난주 1,400 → 4,200
            "Tiny": _series(10, 100),  # 지난주 70 — 기준 아래
            "Flat": _series(300, 300),
        }
    )
    result = await WikiPageviewsInteractor(repository=repo).list_risers(limit=5)
    assert result.current_end == "2026-12-27"
    assert result.previous_start == "2026-12-14"
    assert result.min_baseline == 1000
    assert result.compared == 2
    assert [r.wrestler_name for r in result.risers] == ["Riser"]
    assert result.risers[0].ratio == 3.0
    # 사진을 찾을 열쇠 — 조회수를 센 문서 제목이 그대로 실린다.
    assert result.risers[0].article_title == "Riser (wrestler)"


@pytest.mark.asyncio
async def test_risers_on_empty_table() -> None:
    result = await WikiPageviewsInteractor(repository=_FakeRepo({})).list_risers()
    assert result.risers == []
    assert result.current_end is None
    assert result.compared == 0


class _FakeEvidence:
    """근거 포트 가짜 — 받은 창을 기록해 「오른 주만 본다」를 확인한다."""

    def __init__(self) -> None:
        self.windows: list[tuple[date, date]] = []

    async def title_changes_between(self, start: date, end: date):  # noqa: ANN201
        from kayfabe.domain.services.riser_reasons import TitleChange

        self.windows.append((start, end))
        return [
            TitleChange(
                "WWE Women's Championship", "Bayley", LATEST, "Tiffany Stratton"
            )
        ]

    async def ple_appearances_between(self, start: date, end: date):  # noqa: ANN201
        return []

    async def name_aliases(self):  # noqa: ANN201
        return {}

    async def headlines_between(self, start: date, end: date):  # noqa: ANN201
        from datetime import UTC, datetime

        from kayfabe.domain.services.riser_reasons import Headline

        return [
            Headline(
                "www.fightful.com",
                "Bayley wins gold",
                "https://f/1",
                datetime(2026, 12, 27, tzinfo=UTC),
            ),
            Headline(
                "www.fightful.com",
                "Someone else news",
                "https://f/2",
                datetime(2026, 12, 26, tzinfo=UTC),
            ),
        ]


@pytest.mark.asyncio
async def test_risers_carry_tags_and_headlines_from_current_week() -> None:
    from kayfabe.domain.services.pageview_trend import week_windows

    evidence = _FakeEvidence()
    repo = _FakeRepo({"Bayley": _series(200, 800), "Quiet": _series(200, 300)})
    result = await WikiPageviewsInteractor(
        repository=repo, evidence=evidence
    ).list_risers(limit=5)

    windows = week_windows(LATEST)
    assert evidence.windows == [(windows.current_start, windows.current_end)]
    bayley = next(r for r in result.risers if r.wrestler_name == "Bayley")
    assert [t.kind for t in bayley.tags] == ["title_won"]
    assert [h.title for h in bayley.headlines] == ["Bayley wins gold"]
    quiet = next(r for r in result.risers if r.wrestler_name == "Quiet")
    assert quiet.tags == [] and quiet.headlines == []
