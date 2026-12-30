"""역대 PLE 전적 유스케이스."""

from __future__ import annotations

import pytest

from kayfabe.app.ports.output.ple_career_record_read_repository import (
    PleCareerRecordReadRepository,
)
from kayfabe.app.use_cases.ple_career_record_interactor import (
    PleCareerRecordInteractor,
)
from kayfabe.domain.services.ple_career_results import YearRecord


class FakeRepository(PleCareerRecordReadRepository):
    def __init__(self, titles: dict[str, str], years: dict[str, list[YearRecord]]):
        self._titles = titles
        self._years = years

    async def article_title(self, wrestler_name: str) -> str | None:
        return self._titles.get(wrestler_name)

    async def yearly(self, article_title: str) -> list[YearRecord]:
        return list(self._years.get(article_title, []))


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
