"""역대 PLE 결과표 파서 — 입력은 실제 위키 원문에서 옮긴 줄이다(2026-12-30)."""

from __future__ import annotations

from kayfabe.domain.services.ple_career_results import (
    YearRecord,
    career_total,
    display_title,
    is_wwe_promoted,
    match_order,
    parse_match_line,
    parse_ple_event_list,
    parse_results_tables,
    parse_snme_episode_list,
)


def test_singles_uses_link_target_not_display_name() -> None:
    m = parse_match_line(
        "[[Sami Zayn]] defeated [[Gunther (wrestler)|Gunther]] (c) by [[pinfall]]",
        key="t1m6",
    )
    assert m is not None
    assert m.winners == ("Sami Zayn",)
    assert m.losers == ("Gunther (wrestler)",)


def test_team_names_expand_to_members_and_finish_is_cut() -> None:
    m = parse_match_line(
        "[[A-Town Down Under]] ([[Austin Theory]] and [[Grayson Waller]]) defeated "
        "[[The Judgment Day]] ([[Finn Bálor]] and [[Damian Priest]]) (c) by retrieving "
        "the [[SmackDown Tag Team Championship]] belts",
        key="t1m2",
    )
    assert m is not None
    assert m.winners == ("Austin Theory", "Grayson Waller")
    assert m.losers == ("Finn Bálor", "Damian Priest")


def test_seconds_in_with_parentheses_are_not_counted() -> None:
    m = parse_match_line(
        "[[Brie Bella]] and [[Saraya Bevis|Paige]] (with [[Nikki Bella]]) defeated "
        "[[The Irresistible Forces]] ([[Nia Jax]] and [[Lash Legend]]) (c), "
        "[[Charlotte Flair]] and [[Alexa Bliss]] by [[pinfall]]",
        key="t1m3",
    )
    assert m is not None
    assert m.winners == ("Brie Bella", "Saraya Bevis")
    assert "Nikki Bella" not in m.people
    assert m.losers == ("Nia Jax", "Lash Legend", "Charlotte Flair", "Alexa Bliss")


class TestDescriptionParentheses:
    """선수 이름 뒤 벨트·브랜드 설명 괄호 — 실제 위키 원문(2026-12-30)."""

    def test_champion_vs_champion(self) -> None:
        m = parse_match_line(
            "[[Baron Corbin]] ([[WWE United States Championship|SmackDown's United "
            "States Champion]]) defeated [[The Miz]] ([[WWE Intercontinental "
            "Championship|Raw's Intercontinental Champion]]) (with [[Bo Dallas]] and "
            "[[Curtis Axel]]) by [[pinfall]]",
            key="t1m6",
        )
        assert m is not None
        assert m.winners == ("Baron Corbin",)
        assert m.losers == ("The Miz",)

    def test_brand_after_a_team_keeps_the_members(self) -> None:
        m = parse_match_line(
            "[[The Shield (professional wrestling)|The Shield]] ([[Jon Moxley|Dean "
            "Ambrose]], [[Roman Reigns]], and [[Seth Rollins]]) ([[Raw (WWE brand)|Raw]]) "
            "defeated [[The New Day (professional wrestling)|The New Day]] ([[Big E "
            "(wrestler)|Big E]], [[Kofi Kingston]], and [[Xavier Woods]]) "
            "([[SmackDown (WWE brand)|SmackDown]]) by [[pinfall]]",
            key="t1m4",
        )
        assert m is not None
        assert m.winners == ("Jon Moxley", "Roman Reigns", "Seth Rollins")
        assert m.losers == ("Big E (wrestler)", "Kofi Kingston", "Xavier Woods")

    def test_tag_champions_link_without_the_word_championship(self) -> None:
        m = parse_match_line(
            "[[The Usos]] ([[Jey Uso]] and [[Jimmy Uso]]) ([[SmackDown Tag Team "
            "Champions]]) defeated [[The Bar (professional wrestling)|Cesaro and "
            "Sheamus]] ([[Raw Tag Team Champions]]) by [[pinfall]]",
            key="t1m7",
        )
        assert m is not None
        assert m.winners == ("Jey Uso", "Jimmy Uso")
        # 팀 링크 하나뿐이고 멤버 링크가 없다 — 그 팀 문서만 남는다(사람으로 대조되지 않는다).
        assert m.losers == ("The Bar (professional wrestling)",)

    def test_brand_after_named_people(self) -> None:
        m = parse_match_line(
            "[[Beth Phoenix]], [[Michelle McCool]], and [[Natalya Neidhart|Natalya]] "
            "([[SmackDown (WWE brand)|SmackDown]]) defeated [[Gail Kim]], [[Kelly "
            "Kelly]], and [[Melina Perez|Melina]] ([[Raw (WWE brand)|Raw]]) by [[pinfall]]",
            key="t1m3",
        )
        assert m is not None
        assert m.winners == ("Beth Phoenix", "Michelle McCool", "Natalya Neidhart")
        assert m.losers == ("Gail Kim", "Kelly Kelly", "Melina Perez")


def test_no_contest_counts_everyone_as_drawn() -> None:
    m = parse_match_line(
        "[[Kane (wrestler)|Kane]] vs. [[The Undertaker]] ended in a [[no contest]]",
        key="t1m1",
    )
    assert m is not None
    assert m.drawn == ("Kane (wrestler)", "The Undertaker")
    assert not m.winners and not m.losers


def test_royal_rumble_line_is_skipped() -> None:
    line = "[[Cody Rhodes]] won by last eliminating [[CM Punk]]"
    assert parse_match_line(line, key="t1m5") is None


def test_results_table_skips_dark_matches_and_keys_by_table() -> None:
    text = """
{{Pro wrestling results table
| note1 = dark
| match1 = [[A]] defeated [[B]]
| match2 = [[C]] defeated [[D]] by [[pinfall]]<ref name="x">{{cite web|title=y}}</ref>
}}
{{Pro wrestling results table
| match1 = [[E]] defeated [[F]]{{efn|note [[G]]}}
}}
"""
    matches = parse_results_tables(text)
    assert [(m.key, m.winners, m.losers) for m in matches] == [
        ("t1m2", ("C",), ("D",)),
        ("t2m1", ("E",), ("F",)),
    ]


def test_event_list_reads_year_and_rowspan_rows() -> None:
    text = """==Past events==
====2026====
{|class="wikitable"
|-
|January 20
|[[Evolve 131]]
|-
|January 24
|[[Saturday Night's Main Event XLIII|Saturday Night's Main Event]]
|Venue
|-
|April 18
| rowspan="2" |[[WrestleMania 42]]
| rowspan="2" |[[Allegiant Stadium]]
|-
|April 19
|55,256
|-
|style="x"|
|[[NXT TLC: Tables, Ladders & Chairs (2026)|TLC]]
|}
==Upcoming event schedule==
|-
|May 1
|[[Future Event]]
"""
    events = parse_ple_event_list(text)
    assert [(e.title, e.year) for e in events] == [
        # SNME는 센다 — 주간 방송보다 위의 특집이다(사용자 결정).
        ("Saturday Night's Main Event XLIII", 2026),
        ("WrestleMania 42", 2026),
        ("NXT TLC: Tables, Ladders & Chairs (2026)", 2026),
    ]


def test_win_rate_leaves_draws_out_of_the_denominator() -> None:
    total = career_total([YearRecord(2024, 3, 1, 1), YearRecord(2025, 1, 1, 0)])
    assert (total.wins, total.losses, total.draws, total.matches) == (4, 2, 1, 7)
    assert total.win_rate == round(4 / 6, 4)
    assert YearRecord(2020, draws=2).win_rate is None


class TestPromotion:
    def test_aaa_first_is_not_wwe(self) -> None:
        lead = "{{Infobox wrestling event\n|promotion   = [[Lucha Libre AAA Worldwide]]<br>[[WWE]]{{efn|x}}\n}}"
        assert not is_wwe_promoted(lead)

    def test_wwe_first_co_promotion_counts(self) -> None:
        lead = "|promotion = [[WWE]]<br>[[Lucha Libre AAA Worldwide]]\n"
        assert is_wwe_promoted(lead)

    def test_old_company_names_count(self) -> None:
        assert is_wwe_promoted("|promotion = [[World Wrestling Federation]]\n")
        assert is_wwe_promoted("|promotion = [[World Wrestling Entertainment]]\n")

    def test_missing_field_is_kept(self) -> None:
        assert is_wwe_promoted("{{Infobox wrestling event\n|venue = X\n}}")


def test_snme_episode_list_takes_the_air_year() -> None:
    wikitext = """{| class="wikitable"
! Taping
! Aired
|-
!scope="row" | [[Saturday Night's Main Event I]]
|May 10, 1985
|May 11, 1985
|[[Uniondale, New York]]
|-
!scope="row" | [[Saturday Night's Main Event IV]]
|December 19, 1985
|January 4, 1986
|[[Tampa, Florida]]
|-
!scope="row" | [[Saturday Night's Main Event XXXII]]
|March 18, 2006
|
|[[Detroit, Michigan]]
|}"""
    refs = parse_snme_episode_list(wikitext)
    assert [(r.title, r.year) for r in refs] == [
        ("Saturday Night's Main Event I", 1985),
        ("Saturday Night's Main Event IV", 1986),
        ("Saturday Night's Main Event XXXII", 2006),
    ]


def test_long_template_name_is_read_too() -> None:
    wikitext = (
        "== Results ==\n{{Professional wrestling results table\n"
        "|match1 = [[Finn Bálor]] and [[Samoa Joe]] defeated "
        "[[FTR (professional wrestling)|The Mechanics]] ([[Dash Wilder]] and "
        "[[Scott Dawson (wrestler)|Scott Dawson]]) by [[pinfall]]\n}}"
    )
    (match,) = parse_results_tables(wikitext)
    assert match.winners == ("Finn Bálor", "Samoa Joe")


def test_glossary_links_are_not_people() -> None:
    m = parse_match_line(
        "[[Kevin Owens]] defeated [[Seth Rollins]] ([[Interim championship|interim]]) "
        "by [[pinfall]]",
        key="t1m1",
    )
    assert m is not None
    assert m.losers == ("Seth Rollins",)


def test_display_title_and_card_order() -> None:
    assert display_title("Gunther (wrestler)") == "Gunther"
    assert display_title("Asuka (wrestler)") == "Asuka"
    assert display_title("Seth Rollins") == "Seth Rollins"
    keys = ["t1m10", "t1m2", "t2m1", "t1m1"]
    assert sorted(keys, key=match_order) == ["t1m1", "t1m2", "t1m10", "t2m1"]


def test_nested_team_inside_a_team_is_not_a_person() -> None:
    m = parse_match_line(
        "[[The Bloodline (professional wrestling)|The OG Bloodline]] ([[Roman Reigns]], "
        "[[The Usos]] ([[Jey Uso]] and [[Jimmy Uso]]), and [[Sami Zayn]]) defeated "
        "[[Solo Sikoa]] and [[Jacob Fatu]] by [[pinfall]]",
        key="t1m6",
    )
    assert m is not None
    assert m.winners == ("Roman Reigns", "Jey Uso", "Jimmy Uso", "Sami Zayn")
