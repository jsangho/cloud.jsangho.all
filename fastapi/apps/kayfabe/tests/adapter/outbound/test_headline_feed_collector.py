"""RSS·Atom 파서 — 빠진 칸은 버리고, 엔티티 선언은 읽지 않는다."""

from __future__ import annotations

from datetime import UTC, datetime

from kayfabe.adapter.outbound.collectors.headline_feed_collector import parse_feed

RSS = b"""<?xml version="1.0"?><rss><channel>
<item><title>Bayley vs. Roxanne Perez added</title><link>https://www.fightful.com/a</link>
<pubDate>Sun, 27 Dec 2026 04:17:00 +0000</pubDate></item>
<item><title>No date</title><link>https://www.fightful.com/b</link></item>
<item><title></title><link>https://www.fightful.com/c</link><pubDate>Sun, 27 Dec 2026 04:17:00 +0000</pubDate></item>
</channel></rss>"""

ATOM = b"""<?xml version="1.0"?><feed xmlns="http://www.w3.org/2005/Atom">
<entry><title>Atom headline</title><link href="https://www.cagesideseats.com/x"/>
<updated>2026-12-27T03:41:00Z</updated></entry></feed>"""


def test_rss_keeps_only_complete_items() -> None:
    items = parse_feed(RSS, fallback_source="www.fightful.com")
    assert [(i.title, i.source) for i in items] == [
        ("Bayley vs. Roxanne Perez added", "www.fightful.com")
    ]
    assert items[0].published_at == datetime(2026, 12, 27, 4, 17, tzinfo=UTC)


def test_atom_entries_parse() -> None:
    items = parse_feed(ATOM, fallback_source="x")
    assert [(i.title, i.source) for i in items] == [
        ("Atom headline", "www.cagesideseats.com")
    ]


def test_entity_declarations_are_refused() -> None:
    evil = b'<?xml version="1.0"?><!DOCTYPE r [<!ENTITY a "aaaa">]><rss><channel></channel></rss>'
    assert parse_feed(evil, fallback_source="x") == []
