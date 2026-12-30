"""역대 PLE 순위표."""

from __future__ import annotations

from kayfabe.domain.services.ple_career_results import YearRecord
from kayfabe.domain.services.ple_leaderboards import ple_leaderboards


def _boards(records):  # noqa: ANN001, ANN202
    return {b.key: b for b in ple_leaderboards(records, 2026)}


def test_rate_boards_keep_small_samples_out() -> None:
    boards = _boards(
        {
            "Veteran": [YearRecord(2015, 12, 8), YearRecord(2026, 3, 1)],
            "Rookie": [YearRecord(2026, 3, 0)],
        }
    )
    assert [r.name for r in boards["career-rate"].rows] == ["Veteran"]
    assert boards["career-rate"].rows[0].value == 0.625
    # 올해 판정 4경기 — 바닥(4)을 넘는 건 Veteran뿐이다.
    assert [r.name for r in boards["year-rate"].rows] == ["Veteran"]
    # 같은 3승이면 경기가 많은 쪽이 위다.
    assert [r.name for r in boards["year-wins"].rows] == ["Veteran", "Rookie"]


def test_seasons_count_distinct_years_and_ties_break_by_matches() -> None:
    boards = _boards(
        {
            "A": [YearRecord(2020, 1, 0), YearRecord(2021, 0, 1)],
            "B": [YearRecord(2020, 3, 3), YearRecord(2022, 1, 0)],
        }
    )
    rows = boards["seasons"].rows
    assert [(r.name, r.value) for r in rows] == [("B", 2), ("A", 2)]


def test_empty_boards_are_dropped() -> None:
    boards = _boards({"A": [YearRecord(2019, 1, 1)]})
    assert "year-wins" not in boards
    assert "career-wins" in boards
