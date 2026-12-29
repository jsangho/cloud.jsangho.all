"""선수 위키 0번 절 파서 — 실제 위키텍스트(2026-12-29 받은 것)와 손으로 줄인 조각."""

from __future__ import annotations

from pathlib import Path

import pytest

from kayfabe.domain.services.wrestler_wiki_profile_parser import (
    InfoboxFacts,
    article_url,
    lead_hash,
    lead_plain_text,
    parse_wrestler_infobox,
)
from ontology.app.ports.output.wiki_article_port import reduce_markup

FIXTURES = Path(__file__).resolve().parents[2] / "fixtures" / "wiki_profiles"


def _section(name: str) -> str:
    """어댑터가 건네는 것과 같게 `reduce_markup`을 거친다."""
    return reduce_markup((FIXTURES / f"{name}.wikitext").read_text(encoding="utf-8"))


def test_nested_module_infobox_roman_reigns() -> None:
    facts = parse_wrestler_infobox(_section("roman_reigns"))
    assert facts == InfoboxFacts(
        ring_names=("Leakee", "Roman Leakee", "Roman Reigns"),
        debut="August 19, 2010",
        retired=None,
    )


def test_br_separated_ring_names_iyo_sky() -> None:
    facts = parse_wrestler_infobox(_section("iyo_sky"))
    assert facts is not None
    assert facts.ring_names[:3] == ("Biba Kasai", "Hitokiri", "Io Shirai")
    assert "Tenkū Shōjo Lusca" in facts.ring_names
    assert facts.debut == "March 4, 2007"


def test_year_only_debut_and_mixed_br_forms_penta() -> None:
    facts = parse_wrestler_infobox(_section("pentagon_jr"))
    assert facts is not None
    assert facts.debut == "2007"
    assert len(facts.ring_names) == 14
    assert "Penta El Zero M" in facts.ring_names
    assert facts.ring_names[-1] == "Zaius"


def test_plainlist_ring_names_and_efn_stripped_from_retired() -> None:
    facts = parse_wrestler_infobox(_section("the_undertaker"))
    assert facts is not None
    assert facts.ring_names[0] == "Cain the Undertaker"
    assert facts.ring_names[-1] == "The Undertaker"
    assert facts.debut == "June 26, 1987"
    # `November 22, 2020{{Efn|...}}` — 각주는 지우고 날짜만 받는다.
    assert facts.retired == "November 22, 2020"


def test_no_wrestler_infobox_is_none() -> None:
    assert (
        parse_wrestler_infobox("{{Infobox person\n|name=X\n}}\nX is a person.") is None
    )


@pytest.mark.parametrize(
    "value",
    ["c. 2005", "2007 (Mexico)", "{{unknown template|2007}}", "sometime"],
)
def test_unclean_debut_is_left_empty(value: str) -> None:
    text = f"{{{{Infobox professional wrestler\n|debut = {value}\n}}}}"
    facts = parse_wrestler_infobox(text)
    assert facts is not None
    assert facts.debut is None


def test_start_date_template_debut() -> None:
    text = "{{Infobox professional wrestler\n|debut = {{start date|2010|8|19}}\n}}"
    assert parse_wrestler_infobox(text).debut == "August 19, 2010"  # type: ignore[union-attr]


def test_unknown_template_in_ring_names_drops_the_whole_list() -> None:
    text = (
        "{{Infobox professional wrestler\n"
        "|ring_names = Alpha<br />{{mystery|Beta}}<br />Gamma\n}}"
    )
    assert parse_wrestler_infobox(text).ring_names == ()  # type: ignore[union-attr]


def test_nihongo_ring_name_uses_english() -> None:
    text = (
        "{{Infobox professional wrestler\n"
        "|ring_names = {{ubl|{{nihongo|Io Shirai|紫雷イオ|Shirai Io}}|Iyo Sky}}\n}}"
    )
    assert parse_wrestler_infobox(text).ring_names == ("Io Shirai", "Iyo Sky")  # type: ignore[union-attr]


def test_lead_text_drops_infobox_and_renders_known_templates() -> None:
    lead = lead_plain_text(_section("iyo_sky"))
    assert lead.startswith(
        "Masami Odate (born May 8, 1990) is a Japanese professional wrestler. "
        "She has been signed to WWE since May 2017,"
    )
    assert "{{" not in lead and "|" not in lead and "<" not in lead
    assert "Infobox" not in lead


def test_lead_text_cleans_removed_pronunciation() -> None:
    lead = lead_plain_text(_section("roman_reigns"))
    # `({{IPAc-en|...}}; born ...)` → 발음 틀이 빠진 자리를 정리한다.
    assert lead.startswith('Leati Joseph "Joe" Anoaʻi (born May 25, 1985)')
    assert "Pro Wrestling Illustrated's" in lead  # `{{'}}`


def test_lead_text_keeps_paragraphs() -> None:
    lead = lead_plain_text(_section("pentagon_jr"))
    paragraphs = lead.split("\n\n")
    assert len(paragraphs) == 3
    assert paragraphs[0].startswith("Pentagón Jr. (born February 5, 1985)")
    assert "As of January 2025, he is signed to WWE" in paragraphs[0]


def test_lead_hash_is_stable_and_sensitive() -> None:
    assert lead_hash("a") == lead_hash("a")
    assert lead_hash("a") != lead_hash("a ")
    assert len(lead_hash("a")) == 64


def test_article_url_encodes_non_ascii() -> None:
    assert (
        article_url("Pentagón Jr.") == "https://en.wikipedia.org/wiki/Pentag%C3%B3n_Jr."
    )
    assert article_url("Angel Garza") == "https://en.wikipedia.org/wiki/Angel_Garza"


def test_ubl_with_br_inside_one_argument() -> None:
    # Lizzy Rain · Starboy Charlie (2026-12-29 실측 꼴)
    text = (
        "{{Infobox professional wrestler\n"
        "| ring_names = {{ubl|Lizzy Rain<br>Rayne Leverkusen}}\n"
        "| debut = 2021\n}}"
    )
    facts = parse_wrestler_infobox(text)
    assert facts == InfoboxFacts(
        ring_names=("Lizzy Rain", "Rayne Leverkusen"), debut="2021", retired=None
    )


def test_infobox_wrestler_alias_and_dts_and_hash() -> None:
    # `{{Infobox wrestler}}`(Oba Femi) · `{{dts|...}}`(Dragon Lee) · `{{Hash}}`(Ethan Page)
    text = (
        "{{Infobox wrestler\n"
        "|ring_names = {{Hash}}AllEgo<br />Ethan Page\n"
        "|debut = {{dts|2014|1|1}}\n}}"
    )
    facts = parse_wrestler_infobox(text)
    assert facts == InfoboxFacts(
        ring_names=("#AllEgo", "Ethan Page"), debut="January 1, 2014", retired=None
    )


def test_team_infobox_is_not_a_wrestler_infobox() -> None:
    text = "{{Infobox professional wrestling team\n|names = A<br />B\n}}"
    assert parse_wrestler_infobox(text) is None
