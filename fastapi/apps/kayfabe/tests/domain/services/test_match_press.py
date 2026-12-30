"""경기별 대회 전 보도 — 대회 전·45일 안·보도만·제목 언급."""

from __future__ import annotations

import json
from datetime import UTC, date, datetime

from kayfabe.domain.services.match_press import (
    CorpusDocument,
    MatchCard,
    card_competitor_names,
    press_by_match,
)

START = date(2027, 2, 6)


def _doc(title: str, day: date, url: str = "", domain: str = "www.fightful.com"):
    return CorpusDocument(
        url=url or f"https://{domain}/{title}",
        title=title,
        domain=domain,
        collected_at=datetime(day.year, day.month, day.day, 3, tzinfo=UTC),
    )


def _card(key: str, left: str, right: str) -> MatchCard:
    card = {"format": "singles", "left": {"name": left}, "right": {"name": right}}
    return MatchCard(key, json.dumps(card))


def test_team_card_splits_into_team_and_members() -> None:
    card = {
        "format": "singles",
        "left": {"name": "The 946 — Carmelo Hayes & Cruz Montana"},
    }
    assert card_competitor_names(json.dumps(card)) == [
        "The 946",
        "Carmelo Hayes",
        "Cruz Montana",
    ]


def test_only_press_collected_before_event_within_window() -> None:
    docs = [
        _doc("CM Punk update", date(2027, 2, 1)),
        _doc("CM Punk after the show", date(2027, 2, 6)),  # 대회 당일 — 근거가 아니다
        _doc("CM Punk in the summer", date(2026, 8, 1)),  # 45일 밖
        _doc("CM Punk", date(2027, 2, 2), domain="en.wikipedia.org"),
        _doc(
            "CM Punk | WWE",
            date(2027, 2, 2),
            url="https://www.wwe.com/superstars/cm-punk",
        ),
        _doc("Roman Reigns news", date(2027, 2, 3)),
    ]
    picks = press_by_match(
        docs, [_card("m1", "CM Punk", "Seth Rollins")], event_start=START
    )
    assert [(p.match_key, [d.title for d in p.articles]) for p in picks] == [
        ("m1", ["CM Punk update"])
    ]


def test_newest_first_capped_and_matches_without_press_are_dropped() -> None:
    docs = [_doc(f"Gunther note {i}", date(2027, 1, 20 + i)) for i in range(5)]
    picks = press_by_match(
        docs,
        [_card("a", "Gunther", "Jey Uso"), _card("b", "Nobody", "Someone")],
        event_start=START,
        per_match=2,
    )
    assert len(picks) == 1
    assert [d.title for d in picks[0].articles] == ["Gunther note 4", "Gunther note 3"]
