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


def test_rss_body_is_carried_as_plain_text_for_name_extraction() -> None:
    """본문은 이름을 뽑으려고 잠깐 싣는다 — HTML은 벗기고 엔티티는 푼다."""
    feed = b"""<?xml version="1.0"?><rss xmlns:content="http://purl.org/rss/1.0/modules/content/"><channel>
<item><title>Mystery man comes to Psycho Clown&#8217;s aid</title><link>https://www.postwrestling.com/a</link>
<pubDate>Sun, 27 Dec 2026 14:00:22 +0000</pubDate>
<description>AAA night two recap</description>
<content:encoded><![CDATA[<p>Viewers noted the chest tattoo of NXT&#8217;s <b>Josh Briggs</b>.</p>]]></content:encoded>
</item></channel></rss>"""
    [item] = parse_feed(feed, fallback_source="x")
    assert (
        item.summary
        == "AAA night two recap Viewers noted the chest tattoo of NXT’s Josh Briggs ."
    )
    assert item.body_names == ()  # 이름 판정은 수집 스크립트가 명부로 한다
