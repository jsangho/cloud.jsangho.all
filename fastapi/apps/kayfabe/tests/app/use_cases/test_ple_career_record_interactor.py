"""역대 PLE 전적 유스케이스."""

from __future__ import annotations

import pytest

from kayfabe.app.ports.output.ple_career_record_read_repository import (
    PleCareerRecordReadRepository,
)
from kayfabe.app.use_cases.ple_career_record_interactor import (
    PleCareerRecordInteractor,
)
from kayfabe.domain.services.ple_career_results import (
    CareerMatchEntry,
    MatchSide,
    YearRecord,
)


class FakeRepository(PleCareerRecordReadRepository):
    def __init__(self, titles: dict[str, str], years: dict[str, list[YearRecord]]):
        self._titles = titles
        self._years = years

    async def article_title(self, wrestler_name: str) -> str | None:
        return self._titles.get(wrestler_name)

    async def yearly(self, article_title: str) -> list[YearRecord]:
        return list(self._years.get(article_title, []))

    async def year_matches(
        self, article_title: str, year: int
    ) -> list[CareerMatchEntry]:
        if (article_title, year) != ("Gunther (wrestler)", 2024):
            return []
        return [
            CareerMatchEntry(
                event_title="SummerSlam (2024)",
                match_key="t1m3",
                outcome="win",
                people=(
                    MatchSide("Gunther (wrestler)", "win", "Gunther"),
                    MatchSide("Randy Orton", "loss", "Randy Orton"),
                    MatchSide("Ludwig Kaiser", "loss", None),
                ),
            )
        ]

    async def roster_yearly(self) -> dict[str, list[YearRecord]]:
        by_title = {t: n for n, t in self._titles.items()}
        return {by_title[t]: list(ys) for t, ys in self._years.items() if t in by_title}


@pytest.mark.asyncio
async def test_yearly_record_and_total() -> None:
    repo = FakeRepository(
        {"Gunther": "Gunther (wrestler)"},
        {"Gunther (wrestler)": [YearRecord(2023, 4, 1), YearRecord(2024, 3, 2, 1)]},
    )
    result = await PleCareerRecordInteractor(repository=repo).get_record(" Gunther ")
    assert result is not None
    assert result.article_title == "Gunther (wrestler)"
    assert [(y.year, y.wins, y.losses) for y in result.years] == [
        (2023, 4, 1),
        (2024, 3, 2),
    ]
    assert (result.total.wins, result.total.losses, result.total.draws) == (7, 3, 1)
    assert result.total.win_rate == 0.7


@pytest.mark.asyncio
async def test_missing_profile_or_no_rows_is_none() -> None:
    repo = FakeRepository({"Rookie": "Rookie"}, {})
    interactor = PleCareerRecordInteractor(repository=repo)
    assert await interactor.get_record("Nobody") is None
    assert await interactor.get_record("Rookie") is None


@pytest.mark.asyncio
async def test_leaderboards_name_the_roster_wrestler() -> None:
    repo = FakeRepository(
        {"Gunther": "Gunther (wrestler)"},
        {"Gunther (wrestler)": [YearRecord(2023, 4, 1), YearRecord(2024, 3, 2, 1)]},
    )
    boards = await PleCareerRecordInteractor(repository=repo).leaderboards()
    wins = next(b for b in boards if b.key == "career-wins")
    assert [(r.name, r.value) for r in wins.rows] == [("Gunther", 7)]


@pytest.mark.asyncio
async def test_year_matches_split_sides_and_link_roster_names() -> None:
    repo = FakeRepository({"Gunther": "Gunther (wrestler)"}, {})
    result = await PleCareerRecordInteractor(repository=repo).year_matches(
        "Gunther", 2024
    )
    assert result is not None
    (match,) = result.matches
    assert match.outcome == "win"
    assert [(p.name, p.wrestler_name) for p in match.winners] == [
        ("Gunther", "Gunther")
    ]
    assert [p.name for p in match.losers] == ["Randy Orton", "Ludwig Kaiser"]
    assert (
        await PleCareerRecordInteractor(repository=repo).year_matches("Gunther", 1999)
        is None
    )
