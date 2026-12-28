"""역대 재위 요약 — 지금 재위의 일수, 날 없는 행, 동률."""

from __future__ import annotations

from datetime import date

from kayfabe.domain.services.title_reign_summary import (
    TitleReignEntry,
    reign_days,
    summarize_reigns,
)

TODAY = date(2026, 12, 28)


def _reign(
    order: int,
    champion: str | None,
    *,
    won_on: date | None = None,
    days_held: int | None = None,
    is_current: bool = False,
    is_vacancy: bool = False,
) -> TitleReignEntry:
    return TitleReignEntry(
        sort_order=order,
        champion=champion,
        is_vacancy=is_vacancy,
        reign_number=None,
        won_on=won_on,
        days_held=days_held,
        is_current=is_current,
        event=None,
        location=None,
    )


def test_finished_reign_uses_table_days() -> None:
    assert (
        reign_days(_reign(0, "A", won_on=date(2020, 1, 1), days_held=30), TODAY) == 30
    )


def test_current_reign_counts_to_today() -> None:
    entry = _reign(0, "A", won_on=date(2026, 12, 18), is_current=True)
    assert reign_days(entry, TODAY) == 10


def test_unknown_days_stay_unknown() -> None:
    # 날이 없는 옛 기록은 지어내지 않는다.
    assert reign_days(_reign(0, "A"), TODAY) is None
    assert reign_days(_reign(0, "A", is_current=True), TODAY) is None


def test_summary_none_when_only_vacancies() -> None:
    assert summarize_reigns([], TODAY) is None
    assert summarize_reigns([_reign(0, None, is_vacancy=True)], TODAY) is None


def test_summary_counts_longest_and_ties() -> None:
    entries = [
        _reign(0, "A", days_held=100),
        _reign(1, None, is_vacancy=True, won_on=date(2020, 1, 1)),
        _reign(2, "B", days_held=400),
        _reign(3, "A"),  # 날 없음 → 최장 비교에서 빠진다
        _reign(4, "B", won_on=date(2026, 1, 1), is_current=True),
    ]
    summary = summarize_reigns(entries, TODAY)
    assert summary is not None
    assert summary.reign_count == 4
    assert summary.champion_count == 2
    assert summary.longest is not None
    assert summary.longest.champion == "B"
    assert summary.longest.days == 400
    assert summary.longest.is_current is False
    # 동률이면 전부, 처음 든 순서로.
    assert summary.most_reigns == ("A", "B")
    assert summary.most_reigns_count == 2
    assert summary.undated == 1


def test_current_reign_can_be_longest() -> None:
    entries = [
        _reign(0, "A", days_held=100),
        _reign(1, "B", won_on=date(2025, 12, 28), is_current=True),
    ]
    summary = summarize_reigns(entries, TODAY)
    assert summary is not None and summary.longest is not None
    assert summary.longest.champion == "B"
    assert summary.longest.days == 365
    assert summary.longest.is_current is True
