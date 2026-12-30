"""현 챔피언 목록의 옛 링네임 바꾸기."""

from __future__ import annotations

from kayfabe.app.services.wiki_belt_names import rename_champions
from kayfabe.domain.services.champion_table_parser import WikiChampionRow


def test_renamed_champion_takes_the_current_ring_name() -> None:
    row = WikiChampionRow(
        belt_name="WWE Women's ID Championship",
        champions=("Monica Monroe",),
        team_name=None,
        won_at="2026-10-03",
    )
    (renamed,) = rename_champions((row,))
    assert renamed.champions == ("Serena Thorn",)
    assert renamed.won_at == "2026-10-03"


def test_other_champions_are_untouched() -> None:
    row = WikiChampionRow(
        belt_name="NXT Championship",
        champions=("Grayson Waller",),
        team_name=None,
        won_at="2026-08-30",
    )
    assert rename_champions((row,)) == (row,)
