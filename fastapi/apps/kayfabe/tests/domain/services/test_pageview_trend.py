"""주목도 급상승 — 작은 분모와 빈 날을 걸러내는지."""

from __future__ import annotations

from datetime import date

from kayfabe.domain.services.pageview_trend import WeekTotal, rank_risers, week_windows


def test_week_windows_are_two_adjacent_weeks() -> None:
    w = week_windows(date(2026, 12, 27))
    assert w.current_start == date(2026, 12, 21)
    assert w.current_end == date(2026, 12, 27)
    assert w.previous_start == date(2026, 12, 14)
    assert w.previous_end == date(2026, 12, 20)


def test_rank_filters_small_baseline_and_partial_weeks() -> None:
    current = {
        "Big Riser": WeekTotal(views=6000, days=7),
        "Tiny": WeekTotal(views=900, days=7),  # 지난주 90 → 10배지만 분모가 작다
        "Partial": WeekTotal(views=9000, days=7),  # 지난주가 사흘치뿐
        "Faller": WeekTotal(views=1000, days=7),
        "Steady Riser": WeekTotal(views=3000, days=7),
        "New": WeekTotal(views=5000, days=7),  # 지난주 기록 없음
    }
    previous = {
        "Big Riser": WeekTotal(views=2000, days=7),
        "Tiny": WeekTotal(views=90, days=7),
        "Partial": WeekTotal(views=1500, days=3),
        "Faller": WeekTotal(views=2000, days=7),
        "Steady Riser": WeekTotal(views=2000, days=7),
    }
    risers, compared = rank_risers(current, previous, min_baseline=1000, limit=10)
    assert [r.wrestler_name for r in risers] == ["Big Riser", "Steady Riser"]
    assert risers[0].ratio == 3.0
    assert risers[0].previous_views == 2000
    # 분모에는 오르지 않은 선수(Faller)도 들어간다.
    assert compared == 3


def test_rank_respects_limit() -> None:
    current = {f"W{i}": WeekTotal(views=2000 + i, days=7) for i in range(5)}
    previous = {f"W{i}": WeekTotal(views=1000, days=7) for i in range(5)}
    risers, compared = rank_risers(current, previous, min_baseline=1000, limit=2)
    assert [r.wrestler_name for r in risers] == ["W4", "W3"]
    assert compared == 5
