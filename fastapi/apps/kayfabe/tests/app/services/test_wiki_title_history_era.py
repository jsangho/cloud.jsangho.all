"""폐지 벨트 이력에서 WWE 시절만 남기기(2026-12-30 사용자 — WWE 관련 기록만)."""

from __future__ import annotations

from datetime import date

from kayfabe.app.services.wiki_title_history import wwe_era
from kayfabe.domain.services.title_reign_parser import WikiReign


def _reign(order: int, champion: str | None, won_on: date | None) -> WikiReign:
    return WikiReign(
        order=order,
        lineage_number=None,
        champion=champion,
        is_vacancy=champion is None,
        reign_number=None,
        won_on=won_on,
        days_held=None,
        is_current=False,
        event=None,
        location=None,
    )


def test_reigns_before_wwe_revived_the_belt_are_dropped() -> None:
    reigns = (
        _reign(0, "Jimmy Snuka", date(1992, 4, 25)),
        _reign(1, "Taz", None),  # 날짜 빈 옛 행도 자리로 잘린다
        _reign(2, None, date(2001, 4, 4)),
        _reign(3, "Rob Van Dam", date(2006, 6, 13)),
        _reign(4, "CM Punk", date(2007, 9, 1)),
    )
    kept = wwe_era(reigns, date(2006, 6, 13))
    assert [r.champion for r in kept] == ["Rob Van Dam", "CM Punk"]


def test_no_wwe_era_reign_means_nothing() -> None:
    assert wwe_era((_reign(0, "Taz", date(2000, 1, 1)),), date(2006, 6, 13)) == ()
