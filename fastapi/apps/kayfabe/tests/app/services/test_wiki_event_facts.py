"""위키 대회 문서 → 관중 수·경기 시간.

지키는 것: 짝을 지은 경기에만 시간이 붙고, 모르는 것은 비워 두며, 이미 있는 값을
위키의 빈칸으로 지우지 않는다(멱등).
"""

from __future__ import annotations

import pytest

from kayfabe.app.services.wiki_event_facts import (
    EventFacts,
    WikiEventFactsLookup,
    changes_for,
)
from kayfabe.domain.services.wiki_result_pairing import MatchCandidate
from ontology.app.ports.output.wiki_article_port import (
    WikiArticlePort,
    WikiSection,
    WikiSectionText,
)

LEAD = (
    "{{Infobox wrestling event\n|attendance = 12,935\n|venue = Smoothie King Center\n}}"
)
RESULTS = (
    "{{Pro wrestling results table\n"
    "|match1 = Seth Rollins defeated CM Punk by pinfall\n"
    "|time1 = 26:50\n"
    "|match2 = Rhea Ripley and Iyo Sky fought to a double count-out\n"
    "|time2 = 11:00\n"
    "}}"
)


class _FakeArticles(WikiArticlePort):
    def __init__(self, *, with_results: bool = True) -> None:
        self._with_results = with_results

    async def sections(self, title: str) -> tuple[WikiSection, ...] | None:
        found = [WikiSection(index="1", line="Production", level=2)]
        if self._with_results:
            found.append(WikiSection(index="3", line="Results", level=2))
        return tuple(found)

    async def read_section(self, title: str, index: str) -> WikiSectionText | None:
        text = LEAD if index == "0" else RESULTS
        return WikiSectionText(title=title, index=index, line="", text=text)


CANDIDATES = (
    MatchCandidate(
        key="mitb26-rollins-punk",
        title="Rollins vs Punk",
        participants=("Seth Rollins", "CM Punk"),
    ),
    MatchCandidate(
        key="mitb26-ripley-sky",
        title="Ripley vs Sky",
        participants=("Rhea Ripley", "Iyo Sky"),
    ),
)


@pytest.mark.asyncio
async def test_paired_match_gets_duration_and_draw_stays_empty() -> None:
    facts = await WikiEventFactsLookup(_FakeArticles()).find(
        "money-in-the-bank", CANDIDATES
    )
    assert facts is not None
    assert facts.attendance == 12935
    assert facts.durations == {"mitb26-rollins-punk": 1610}
    assert facts.unpaired == 1


@pytest.mark.asyncio
async def test_unknown_event_is_none() -> None:
    assert (
        await WikiEventFactsLookup(_FakeArticles()).find("bad-blood", CANDIDATES)
        is None
    )


@pytest.mark.asyncio
async def test_no_results_section_still_reads_attendance() -> None:
    facts = await WikiEventFactsLookup(_FakeArticles(with_results=False)).find(
        "money-in-the-bank", CANDIDATES
    )
    assert facts is not None
    assert facts.attendance == 12935
    assert facts.durations == {}


def test_changes_only_new_or_different_values() -> None:
    facts = EventFacts(attendance=12935, durations={"a": 100, "b": 200})
    assert changes_for(12935, {"a": 100, "b": 150}, facts) == (None, {"b": 200})
    assert changes_for(None, {}, facts) == (12935, {"a": 100, "b": 200})


def test_wiki_blank_never_erases_existing_values() -> None:
    assert changes_for(12935, {"a": 100}, EventFacts(attendance=None)) == (None, {})
