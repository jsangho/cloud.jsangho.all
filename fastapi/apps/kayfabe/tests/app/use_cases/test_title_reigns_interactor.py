"""역대 재위 유스케이스 — 가짜 포트만 쓴다."""

from __future__ import annotations

from datetime import date

import pytest

from kayfabe.app.ports.output.title_reign_read_repository import (
    BeltReignRows,
    TitleReignReadRepository,
)
from kayfabe.app.use_cases.title_reigns_interactor import TitleReignsInteractor
from kayfabe.domain.services.title_reign_summary import TitleReignEntry


class _FakeRepo(TitleReignReadRepository):
    def __init__(self, rows: dict[str, BeltReignRows]) -> None:
        self._rows = rows

    async def list_by_belt(self, belt_name: str) -> BeltReignRows | None:
        return self._rows.get(belt_name)


def _entry(order: int, champion: str | None, **kw: object) -> TitleReignEntry:
    base: dict[str, object] = {
        "sort_order": order,
        "champion": champion,
        "is_vacancy": champion is None,
        "reign_number": 1,
        "won_on": None,
        "days_held": None,
        "is_current": False,
        "event": None,
        "location": None,
    }
    base.update(kw)
    return TitleReignEntry(**base)  # type: ignore[arg-type]


@pytest.mark.asyncio
async def test_unknown_belt_gives_empty_not_zeros() -> None:
    interactor = TitleReignsInteractor(
        repository=_FakeRepo({}), today=lambda: date(2026, 12, 28)
    )
    result = await interactor.get_belt_reigns("WWE ID Women's Championship")
    assert result.reigns == []
    assert result.summary is None
    assert result.source_title is None


@pytest.mark.asyncio
async def test_rows_carry_days_and_vacancy_has_none() -> None:
    rows = BeltReignRows(
        source_title="List of WWE Champions",
        source_revision="123",
        entries=[
            _entry(0, "A", won_on=date(2026, 1, 1), days_held=50),
            _entry(1, None, won_on=date(2026, 2, 20), days_held=3),
            _entry(2, "B", won_on=date(2026, 12, 18), is_current=True),
        ],
    )
    interactor = TitleReignsInteractor(
        repository=_FakeRepo({"Belt": rows}), today=lambda: date(2026, 12, 28)
    )
    result = await interactor.get_belt_reigns("Belt")
    assert result.today == "2026-12-28"
    assert [r.days for r in result.reigns] == [50, None, 10]
    assert result.reigns[1].is_vacancy is True
    assert result.reigns[0].won_on == "2026-01-01"
    assert result.summary is not None
    assert result.summary.reign_count == 2
    assert result.summary.longest is not None
    assert result.summary.longest.champion == "A"
