from datetime import UTC, date, datetime

from kayfabe.domain.services.pre_event_press import (
    PressHeadline,
    UpcomingEvent,
    event_base_name,
    select_pre_event_press,
)

TODAY = date(2027, 1, 10)
RUMBLE = UpcomingEvent(
    slug="royal-rumble-2027",
    label="Royal Rumble 2027",
    start_date=date(2027, 2, 6),
    participants=("CM Punk", "Seth Rollins"),
)


def _h(url, title, *, category="news", day=9, body=()):
    return PressHeadline(
        url=url,
        title=title,
        category=category,
        published_at=datetime(2027, 1, day, tzinfo=UTC),
        body_names=tuple(body),
    )


def test_event_base_name_drops_year_and_edition():
    assert event_base_name("Royal Rumble 2027") == "Royal Rumble"
    assert event_base_name("WrestleMania 43") == "WrestleMania"


def test_participant_or_event_name_in_title_is_picked():
    picks = select_pre_event_press(
        [
            _h("u1", "CM Punk injury update"),
            _h("u2", "Royal Rumble 2027 ticket news"),
            _h("u3", "Unrelated wrestler signs deal"),
        ],
        [RUMBLE],
        today=TODAY,
    )
    assert [p.url for p in picks] == ["u1", "u2"]
    assert picks[0].event_slug == "royal-rumble-2027"


def test_body_names_link_a_masked_title():
    picks = select_pre_event_press(
        [_h("u1", "Backstage note on a top star", body=["Seth Rollins"])],
        [RUMBLE],
        today=TODAY,
    )
    assert picks[0].matched == ("Seth Rollins",)


def test_reports_opinion_and_ingested_are_skipped():
    picks = select_pre_event_press(
        [
            _h("u1", "CM Punk Raw results", category="weekly"),
            _h("u2", "Royal Rumble 2027 predictions"),
            _h("u3", "CM Punk news"),
        ],
        [RUMBLE],
        today=TODAY,
        already_ingested=frozenset({"u3"}),
    )
    assert picks == []


def test_event_outside_window_or_without_date_is_ignored():
    far = UpcomingEvent("wm43", "WrestleMania 43", date(2027, 4, 10), ("CM Punk",))
    undated = UpcomingEvent("bad-blood", "Bad Blood", None, ("CM Punk",))
    assert (
        select_pre_event_press([_h("u1", "CM Punk news")], [far, undated], today=TODAY)
        == []
    )


def test_more_matches_rank_first_and_limit_applies():
    picks = select_pre_event_press(
        [
            _h("u1", "CM Punk update", day=9),
            _h("u2", "CM Punk and Seth Rollins face off", day=1),
            _h("u3", "Seth Rollins update", day=8),
        ],
        [RUMBLE],
        today=TODAY,
        limit=2,
    )
    assert [p.url for p in picks] == ["u2", "u1"]


def test_numbered_listicles_are_skipped():
    picks = select_pre_event_press(
        [
            _h(
                "u1",
                "Former stars to return during Royal Rumble 2027: Three for the women",
            ),
            _h("u2", "TNA stars to enter Royal Rumble 2027: Four surprise entrants"),
        ],
        [RUMBLE],
        today=TODAY,
    )
    assert picks == []
