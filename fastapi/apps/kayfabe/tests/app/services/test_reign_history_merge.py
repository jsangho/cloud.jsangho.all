"""이력 표 + 위키 역대 재위 합치기 — 입력은 2026-12-30 운영 실측에서 옮겼다."""

from __future__ import annotations

from kayfabe.app.services.reign_history import (
    AcquisitionRecord,
    WikiReign,
    champion_people,
    merge_title_history,
)

ROSTER = {
    "carmelo hayes": "Carmelo Hayes",
    "stardust": "Cody Rhodes",
    "cody rhodes": "Cody Rhodes",
    "the miz": "The Miz",
}


def _merge(acq: list[AcquisitionRecord], reigns: list[WikiReign]):
    return merge_title_history(acquisitions=acq, reigns=reigns, roster=ROSTER)


def _of(rows, who: str) -> list[tuple[str, str]]:
    return sorted((r.belt_name, r.won_at) for r in rows if r.competitor_name == who)


def test_past_reign_missing_from_history_comes_from_wiki() -> None:
    rows = _merge(
        [
            AcquisitionRecord(
                "Carmelo Hayes",
                "World Tag Team Championship",
                "Raw — December 28, 2026",
                "board",
            )
        ],
        [
            WikiReign(
                "WWE United States Championship",
                "Carmelo Hayes",
                "2025-12-19",
                "SmackDown",
            ),
            WikiReign(
                "World Tag Team Championship",
                "Penta and Je'Von Evans",
                "2026-11-07",
                "Crown Jewel",
            ),
        ],
    )
    assert _of(rows, "Carmelo Hayes") == [
        ("WWE United States Championship", "SmackDown — December 19, 2025"),
        # 보드에서 온 최근 재위는 위키 이력이 아직 모르므로 남는다.
        ("World Tag Team Championship", "Raw — December 28, 2026"),
    ]


def test_catalog_row_on_a_wiki_covered_belt_is_replaced() -> None:
    """방어전이 획득으로 적힌 카탈로그 행(The Miz · WrestleMania 27)이 사라진다."""
    rows = _merge(
        [
            AcquisitionRecord(
                "The Miz",
                "WWE Championship",
                "WrestleMania 27 — April 3, 2011",
                "real:20",
            )
        ],
        [
            WikiReign(
                "Undisputed WWE Championship", "Bruno Sammartino", "1963-05-17", "TV"
            ),
            WikiReign("Undisputed WWE Championship", "The Miz", "2010-11-22", "Raw"),
        ],
    )
    assert _of(rows, "The Miz") == [
        ("Undisputed WWE Championship", "Raw — November 22, 2010")
    ]


def test_catalog_row_older_than_the_wiki_history_is_kept() -> None:
    """같은 이름의 옛 벨트(2002~2013 World Heavyweight)는 위키 이력 문서에 없다."""
    rows = _merge(
        [
            AcquisitionRecord(
                "The Miz",
                "World Heavyweight Championship",
                "Raw — November 25, 2013",
                "real:20",
            )
        ],
        [
            WikiReign(
                "World Heavyweight Championship",
                "Seth Rollins",
                "2023-05-27",
                "Night of Champions",
            )
        ],
    )
    assert ("World Heavyweight Championship", "Raw — November 25, 2013") in _of(
        rows, "The Miz"
    )


def test_universal_rows_are_not_replaced_by_the_wwe_championship_history() -> None:
    rows = _merge(
        [
            AcquisitionRecord(
                "The Miz",
                "Universal Championship",
                "SummerSlam — August 20, 2017",
                "real:20",
            )
        ],
        [
            WikiReign(
                "Undisputed WWE Championship", "Bruno Sammartino", "1963-05-17", "TV"
            )
        ],
    )
    assert _of(rows, "The Miz") == [
        ("Universal Championship", "SummerSlam — August 20, 2017")
    ]


def test_board_row_matching_a_wiki_reign_within_tolerance_is_not_doubled() -> None:
    rows = _merge(
        [
            AcquisitionRecord(
                "Carmelo Hayes",
                "United States Championship",
                "SmackDown — December 23, 2025",
                "board",
            )
        ],
        [
            WikiReign(
                "WWE United States Championship",
                "Carmelo Hayes",
                "2025-12-19",
                "SmackDown",
            )
        ],
    )
    assert len(_of(rows, "Carmelo Hayes")) == 1


def test_old_ring_names_map_to_the_roster_name() -> None:
    rows = _merge(
        [],
        [
            WikiReign(
                "WWE Tag Team Championship", "Stardust and Goldust", "2015-01-01", None
            )
        ],
    )
    assert _of(rows, "Cody Rhodes")
    # 명부에도 이력에도 없는 사람(레전드)은 펴지 않는다.
    assert not _of(rows, "Goldust")


def test_retired_belt_rows_pass_through() -> None:
    row = AcquisitionRecord(
        "Charlotte Flair",
        "WWE Divas Championship",
        "Night of Champions — September 20, 2015",
        "real:20",
    )
    assert _merge([row], []) == [row]


def test_champion_people_splits_teams_and_freebird() -> None:
    assert champion_people(
        "The Vision (Austin Theory and Logan Paul/Bron Breakker)"
    ) == [
        "Austin Theory",
        "Logan Paul",
        "Bron Breakker",
    ]
    assert champion_people("Penta and Je'Von Evans") == ["Penta", "Je'Von Evans"]
    assert champion_people("Carmelo Hayes") == ["Carmelo Hayes"]


def test_dateless_reign_takes_previous_date_plus_days() -> None:
    rows = _merge(
        [
            AcquisitionRecord(
                "The Miz",
                "World Tag Team Championship",
                "WrestleMania 40 Night 1 — April 6, 2024",
                "real:20",
            )
        ],
        [
            WikiReign(
                "World Tag Team Championship",
                "Judgment Day",
                "2024-02-26",
                "Raw",
                days=40,
            ),
            WikiReign(
                "World Tag Team Championship",
                "Awesome Truth (The Miz and R-Truth)",
                None,
                "WrestleMania XL Night 1",
            ),
        ],
    )
    assert _of(rows, "The Miz") == [
        ("World Tag Team Championship", "WrestleMania XL Night 1 — April 6, 2024")
    ]


def test_catalog_row_with_another_lineage_name_on_the_same_day_is_dropped() -> None:
    rows = _merge(
        [
            AcquisitionRecord(
                "Cody Rhodes",
                "WWE Tag Team Championship",
                "Night of Champions — September 19, 2010",
                "real:20",
            )
        ],
        [
            WikiReign(
                "WWE Tag Team Championship", "The Usos", "2016-09-11", "Backlash"
            ),
            WikiReign(
                "World Tag Team Championship",
                "Cody Rhodes and Drew McIntyre",
                "2010-09-19",
                "Night of Champions",
            ),
        ],
    )
    assert _of(rows, "Cody Rhodes") == [
        ("World Tag Team Championship", "Night of Champions — September 19, 2010")
    ]


def test_old_world_tag_team_belt_rows_before_the_name_reuse_stay() -> None:
    row = AcquisitionRecord(
        "CM Punk", "World Tag Team Championship", "Raw — October 27, 2008", "real:20"
    )
    rows = _merge(
        [row],
        [
            WikiReign(
                "World Tag Team Championship", "Edge and Christian", "2002-10-20", None
            )
        ],
    )
    assert _of(rows, "CM Punk") == [
        ("World Tag Team Championship", "Raw — October 27, 2008")
    ]


def test_retired_belt_history_replaces_wrong_catalog_rows() -> None:
    """Brie Bella 디바스 — 카탈로그는 2011-11-20(없는 날), 위키는 2011-04-11."""
    rows = _merge(
        [
            AcquisitionRecord(
                "Brie Bella",
                "WWE Divas Championship",
                "Night of Champions — November 20, 2011",
                "real:20",
            )
        ],
        [
            WikiReign(
                "WWE Divas Championship",
                "Michelle McCool",
                "2008-07-20",
                "The Great American Bash",
            ),
            WikiReign("WWE Divas Championship", "Brie Bella", "2011-04-11", "Raw"),
        ],
    )
    assert _of(rows, "Brie Bella") == [
        ("WWE Divas Championship", "Raw — April 11, 2011")
    ]


def test_old_world_tag_team_catalog_row_is_replaced_by_the_old_belt_history() -> None:
    rows = _merge(
        [
            AcquisitionRecord(
                "CM Punk",
                "World Tag Team Championship",
                "ECW — August 4, 2008",
                "real:20",
            )
        ],
        [
            WikiReign(
                "World Tag Team Championship (1971–2010)",
                "Luke Graham and Tarzan Tyler",
                "1971-06-03",
                None,
            ),
            WikiReign(
                "World Tag Team Championship (1971–2010)",
                "CM Punk and Kofi Kingston",
                "2008-10-27",
                "Raw",
            ),
        ],
    )
    assert _of(rows, "CM Punk") == [
        ("World Tag Team Championship (1971–2010)", "Raw — October 27, 2008")
    ]


def test_pre_2016_wwe_tag_team_rows_fold_into_the_world_tag_team_lineage() -> None:
    """Rey Mysterio 2004 카탈로그 행 — 2002년 계보는 지금의 World Tag Team 이력이다."""
    rows = _merge(
        [
            AcquisitionRecord(
                "Rey Mysterio",
                "WWE Tag Team Championship",
                "No Way Out — February 18, 2004",
                "real:20",
            )
        ],
        [
            WikiReign(
                "World Tag Team Championship",
                "Edge and Rey Mysterio",
                "2002-11-05",
                "SmackDown!",
            )
        ],
    )
    assert _of(rows, "Rey Mysterio") == [
        ("World Tag Team Championship", "SmackDown! — November 5, 2002")
    ]
