"""정보 상자 관중 수 파서. 실측한 세 꼴(SummerSlam·WarGames 2026)을 그대로 쓴다."""

from __future__ import annotations

from kayfabe.domain.services.event_infobox_parser import parse_attendance


def test_single_number() -> None:
    text = "{{Infobox wrestling event\n|attendance = 40,279\n|venue = Daikin Park\n}}"
    assert parse_attendance(text) == 40279


def test_combined_line_wins_over_nights() -> None:
    text = (
        "|attendance = {{plainlist|\n* Night 1: 36,683\n* Night 2: 33,086\n"
        "* Combined: 69,769}}\n|venue = MetLife Stadium"
    )
    assert parse_attendance(text) == 69769


def test_nights_without_total_are_summed() -> None:
    text = (
        "|attendance = {{plainlist|\n* Night 1: 36,683\n* Night 2: 33,086}}\n|venue = X"
    )
    assert parse_attendance(text) == 69769


def test_refs_and_comments_are_ignored() -> None:
    text = "|attendance = 12,935<ref>{{cite web|date=June 2026|id=2026}}</ref><!-- 2025 -->\n|city = X"
    assert parse_attendance(text) == 12935


def test_unknown_is_none_not_zero() -> None:
    assert parse_attendance("|attendance = TBA\n|venue = X") is None
    assert parse_attendance("|venue = X") is None
    assert parse_attendance("") is None
