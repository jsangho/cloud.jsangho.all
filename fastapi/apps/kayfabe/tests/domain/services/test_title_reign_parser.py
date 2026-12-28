"""타이틀 이력 파서. 행 모양은 2026-12-28 실측(20개 문서)에서 그대로 옮겼다."""

from __future__ import annotations

from datetime import date

from kayfabe.domain.services.title_reign_parser import (
    agrees_with_board,
    parse_title_reigns,
)

TEXT = """
{{Professional wrestling title history top|active=yes|days2=yes}}
{{PWtitlereign|type=promotion|sort number=0.5|name=WWE: SmackDown}}
{{Professional wrestling title history middle
|number   = 1
|champion = {{sortname|Lyra|Valkyria}}
|reign    = 1
|date     = {{dts|January 13, 2025}}
|days     = {{age in days|January 13, 2025|June 7, 2025}}
|location = San Jose, CA
|event    = Raw
|notes    = Inaugural.
}}
{{PWtitlereign
|type     = vacated
|date     = {{dts|April 30, 2019}}
|event    = SmackDown
|notes    = Injury.
}}
{{PWtitlereign
|number   = 40
|champion = {{sort|The Tongans|The MFTs}}<br>{{small|(Tama Tonga and Talla Tonga)}}
|reign    = 1<br>{{small|(3, 1)}}
|date     = {{dts|August 14, 2026}}
|days     = {{age in days|August 14, 2026}}+
|location = Boston, MA
|event    = SmackDown
}}
"""


def test_reads_reigns_and_vacancy_skips_promotion() -> None:
    first, vacancy, current = parse_title_reigns(TEXT)

    assert first.champion == "Lyra Valkyria"
    assert first.lineage_number == 1
    assert first.won_on == date(2025, 1, 13)
    assert first.days_held == 145
    assert not first.is_current
    assert first.event == "Raw"

    assert vacancy.is_vacancy
    assert vacancy.champion is None
    assert vacancy.won_on == date(2019, 4, 30)

    assert current.champion == "The MFTs (Tama Tonga and Talla Tonga)"
    assert current.reign_number == 1
    assert current.is_current
    assert current.days_held is None  # 오늘 기준으로 읽는 쪽이 센다


def test_placeholder_row_is_not_a_reign() -> None:
    text = (
        "{{PWtitlereign|type=vacated|date={{dts|December 21, 2026}}}}\n"
        "{{PWtitlereign\n|number =\n|champion = TBD\n|date = {{dts|January 11, 2027}}\n}}"
    )
    (only,) = parse_title_reigns(text)
    assert only.is_vacancy
    assert only.is_current  # 마지막 행이 공석이면 지금 공석이다


def test_partial_old_date_is_not_invented() -> None:
    text = (
        "{{PWtitlereign\n|number = 1\n|champion = Buddy Rogers\n"
        "|date = {{dts|1963|04}}\n|days = 22\n}}"
    )
    (old,) = parse_title_reigns(text)
    assert old.won_on is None
    assert old.days_held == 22


def test_numeric_age_in_days() -> None:
    text = (
        "{{PWtitlereign\n|number = 7\n|champion = X\n|date = {{dts|2020|1|1}}\n"
        "|days = {{age in days|2020|1|1|2020|1|31}}\n}}"
    )
    (row,) = parse_title_reigns(text)
    assert row.won_on == date(2020, 1, 1)
    assert row.days_held == 30


class TestAgreesWithBoard:
    REIGNS = parse_title_reigns(TEXT)

    def test_same_date_and_name(self) -> None:
        assert agrees_with_board(
            self.REIGNS, date(2026, 8, 14), ("Tama Tonga", "Talla Tonga")
        )
        assert agrees_with_board(self.REIGNS, date(2026, 8, 14), ("The MFTs",))

    def test_same_date_other_name_is_rejected(self) -> None:
        # 2026-12-28 ID 여자: 날짜는 같고 이름이 달랐다.
        assert not agrees_with_board(self.REIGNS, date(2026, 8, 14), ("Monica Monroe",))

    def test_other_date_is_rejected(self) -> None:
        assert not agrees_with_board(self.REIGNS, date(2026, 8, 15), ("The MFTs",))

    def test_vacancy_needs_empty_board(self) -> None:
        reigns = parse_title_reigns(
            "{{PWtitlereign|type=vacated|date={{dts|December 21, 2026}}}}"
        )
        assert agrees_with_board(reigns, date(2026, 12, 21), ())
        assert not agrees_with_board(reigns, date(2026, 12, 21), ("Iyo Sky",))

    def test_unknown_board_date_is_rejected(self) -> None:
        assert not agrees_with_board(self.REIGNS, None, ("The MFTs",))
