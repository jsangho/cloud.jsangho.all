"""급상승 근거 — 이름을 단어 단위로 찾고, 없는 근거를 만들지 않는지."""

from __future__ import annotations

from datetime import UTC, date, datetime

from kayfabe.domain.services.riser_reasons import (
    Headline,
    PleAppearance,
    TitleChange,
    headlines_for,
    mentions,
    tags_for,
)


def test_mentions_is_word_bounded_and_accent_blind() -> None:
    assert mentions("Penta", "Penta retains the title")
    assert not mentions("Penta", "Pentagon Jr. returns")
    assert mentions("Finn Bálor", "Finn Balor attacked on Raw")
    assert mentions("Rey Fénix", "rey fénix vs. Andrade")
    assert not mentions("", "anything")


def test_title_won_and_lost_tags() -> None:
    change = TitleChange(
        belt_name="WWE Intercontinental Championship",
        champion="Chad Gable",
        won_on=date(2026, 12, 12),
        previous_champion="Ethan Page",
    )
    assert [
        t.kind for t in tags_for("Chad Gable", title_changes=[change], appearances=[])
    ] == ["title_won"]
    assert [
        t.kind for t in tags_for("Ethan Page", title_changes=[change], appearances=[])
    ] == ["title_lost"]
    assert tags_for("Bayley", title_changes=[change], appearances=[]) == []


def test_tag_team_champion_string_counts_each_member() -> None:
    change = TitleChange(
        belt_name="WWE Tag Team Championship",
        champion="The MFTs (Tama Tonga and Talla Tonga)",
        won_on=date(2026, 12, 22),
        previous_champion=None,
    )
    tags = tags_for("Talla Tonga", title_changes=[change], appearances=[])
    assert [t.label for t in tags] == ["WWE Tag Team Championship 획득"]


def test_ple_win_beats_appearance_and_same_event_folds() -> None:
    day = date(2026, 12, 12)
    appearances = [
        PleAppearance("Wrestlepalooza", day, "Sami Zayn Kevin Owens", "Sami Zayn"),
        PleAppearance("Wrestlepalooza", day, "Sami Zayn Gunther", "Sami Zayn"),
        PleAppearance("Wrestlepalooza", day, "Finn Bálor Gunther", "Finn Bálor"),
    ]
    zayn = tags_for("Sami Zayn", title_changes=[], appearances=appearances)
    assert [(t.kind, t.label) for t in zayn] == [("ple_win", "Wrestlepalooza 승리")]
    gunther = tags_for("Gunther", title_changes=[], appearances=appearances)
    assert [t.kind for t in gunther] == ["ple_match"]


def test_headlines_newest_first_dedup_and_limit() -> None:
    def h(title: str, day: int, source: str = "a") -> Headline:
        return Headline(
            source,
            title,
            f"https://x/{title}/{source}",
            datetime(2026, 12, day, tzinfo=UTC),
        )

    items = [
        h("Bayley vs. Roxanne Perez added", 24),
        h("Bayley vs. Roxanne Perez added", 25, source="b"),  # 전재 — 하나만
        h("Liv Morgan reacts to scrapped match against Bayley", 26),
        h("Bayleyville is not a person", 27),
        h("Bayley news three", 21),
        h("Bayley news four", 20),
    ]
    picked = headlines_for("Bayley", items, limit=3)
    assert [p.title for p in picked] == [
        "Liv Morgan reacts to scrapped match against Bayley",
        "Bayley vs. Roxanne Perez added",
        "Bayley news three",
    ]


def test_active_ring_name_counts_as_the_wrestler() -> None:
    """Ludwig Kaiser는 El Grande Americano로 나온다 — 기사·카드는 그 이름으로 쓴다."""
    item = Headline(
        "www.fightful.com",
        "El Grande Americano wins mask match",
        "https://f/x",
        datetime(2026, 12, 27, tzinfo=UTC),
    )
    assert headlines_for("Ludwig Kaiser", [item]) == []
    assert headlines_for("Ludwig Kaiser", [item], aliases=("El Grande Americano",)) == [
        item
    ]
    ple = PleAppearance(
        "Wrestlepalooza",
        date(2026, 12, 12),
        "El Grande Americano | Penta",
        "El Grande Americano",
    )
    tags = tags_for(
        "Ludwig Kaiser",
        title_changes=[],
        appearances=[ple],
        aliases=("El Grande Americano",),
    )
    assert [t.kind for t in tags] == ["ple_win"]
