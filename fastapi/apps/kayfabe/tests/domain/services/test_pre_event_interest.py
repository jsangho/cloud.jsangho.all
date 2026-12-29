"""대회 전 위키 관심도 — 시점 고정을 못 박는다. DB·네트워크 0회."""

from __future__ import annotations

from datetime import date, timedelta

from kayfabe.domain.services.pre_event_interest import (
    INTEREST_WINDOW_DAYS,
    interest_cutoff,
    interest_span,
    summarize_interest,
)

_EVENT = date(2026, 10, 10)


def _days(first: date, count: int, views: int) -> list[tuple[date, int]]:
    return [(first + timedelta(days=i), views) for i in range(count)]


def test_cutoff_is_the_event_day_when_generated_before_it() -> None:
    assert interest_cutoff(_EVENT, date(2026, 10, 1)) == date(2026, 10, 1)


def test_cutoff_never_passes_the_event_day_when_regenerated_after_it() -> None:
    """대회 뒤에 다시 만들어도 대회일에서 자른다 — 결과가 만든 급등을 막는다."""
    assert interest_cutoff(_EVENT, date(2026, 12, 29)) == _EVENT


def test_unknown_event_date_means_no_interest() -> None:
    assert interest_cutoff(None, date(2026, 12, 29)) is None


def test_span_ends_the_day_before_cutoff() -> None:
    start, end = interest_span(_EVENT)
    assert end == date(2026, 10, 9)
    assert start == date(2026, 9, 26)
    assert (end - start).days + 1 == 2 * INTEREST_WINDOW_DAYS


def test_event_day_and_later_views_are_excluded() -> None:
    """**핵심.** 포트가 대회일 이후 값을 돌려줘도 요약에 섞이지 않는다."""
    before = _days(date(2026, 9, 26), 14, 100)  # 9/26 ~ 10/09
    spike = _days(_EVENT, 5, 1_000_000)  # 대회일 포함 이후 — 결과가 만든 급등
    summary = summarize_interest("Iyo Sky", before + spike, _EVENT)

    assert summary is not None
    assert summary.recent_views == 700
    assert summary.previous_views == 700
    assert summary.recent_start == date(2026, 10, 3)
    assert summary.recent_end == date(2026, 10, 9)
    assert summary.ratio == 1.0


def test_recent_and_previous_weeks_are_split_at_seven_days() -> None:
    previous = _days(date(2026, 9, 26), 7, 100)
    recent = _days(date(2026, 10, 3), 7, 300)
    summary = summarize_interest("A", previous + recent, _EVENT)
    assert summary is not None
    assert (summary.previous_views, summary.recent_views) == (700, 2100)
    assert summary.ratio == 3.0


def test_days_older_than_the_span_are_ignored() -> None:
    old = _days(date(2026, 9, 1), 10, 999_999)
    summary = summarize_interest("A", old + _days(date(2026, 9, 26), 14, 10), _EVENT)
    assert summary is not None
    assert summary.previous_views == 70


def test_a_missing_day_drops_the_option() -> None:
    """빈칸이 만든 배율은 주목이 아니다."""
    rows = _days(date(2026, 9, 26), 14, 100)
    del rows[3]
    assert summarize_interest("A", rows, _EVENT) is None


def test_a_missing_day_cannot_be_filled_by_a_post_event_day() -> None:
    rows = _days(date(2026, 9, 26), 13, 100) + [(_EVENT, 100)]
    assert summarize_interest("A", rows, _EVENT) is None


def test_zero_previous_week_has_no_ratio() -> None:
    rows = _days(date(2026, 9, 26), 7, 0) + _days(date(2026, 10, 3), 7, 5)
    summary = summarize_interest("A", rows, _EVENT)
    assert summary is not None
    assert summary.ratio is None
