"""헤드라인 분류 — 2026-12-28 피드 실제 제목으로."""

from __future__ import annotations

import pytest

from kayfabe.domain.services.headline_classifier import NEWS, PLE, WEEKLY, classify

ROSTER = ["Bayley", "Logan Paul", "Liv Morgan", "Chelsea Green"]


@pytest.mark.parametrize(
    ("title", "expected"),
    [
        (
            "WWE SMACKDOWN RESULTS (12/25): Corbridge’s report on Danhausen vs. Saints",
            (WEEKLY, "SmackDown"),
        ),
        ("WWE SmackDown Results 12/25/26", (WEEKLY, "SmackDown")),
        (
            "WWE EVOLVE TV RESULTS (12/16): Harlem Lewis vs. Harley Riggins",
            (WEEKLY, "Evolve"),
        ),
        ("WWE Wrestlepalooza 2026 Results: Sami Zayn retains", (PLE, "Wrestlepalooza")),
        ("NXT Stand & Deliver Results 4/4/27", (PLE, "Stand & Deliver")),
        (
            "Liv Morgan Reacts To WWE Scrapping Advertised Title Match Against Bayley",
            (NEWS, None),
        ),
        ("Logan Paul Reveals Issues With Medical Team", (NEWS, None)),
        ("WWE SMACKDOWN PREVIEW (12/25): Announced matches", (NEWS, None)),
        (
            "POST NEWS: Mustafa Ali in AEW, KAIRI appears & Chelsea Green has surgery",
            (NEWS, None),
        ),
    ],
)
def test_wwe_titles_are_classified(
    title: str, expected: tuple[str, str | None]
) -> None:
    got = classify(title, ROSTER)
    assert got is not None
    assert (got.category, got.show) == expected


@pytest.mark.parametrize(
    "title",
    [
        "AEW Collision: Holiday Bash Review 12/26/26",
        "AEW DYNAMITE RESULTS (12/23): Keller’s report on Nick Wayne",
        "TNA iMPACT Results 12/24/26",
        "Stardom – Year-End Xmas Night Results: KAIRI returns",
        "FREE PODCAST 12/25 – Wade Keller Post-Show – WWE Smackdown: Keller’s report",
        "Paige On Winning AEW Women's World Title",
    ],
)
def test_other_promotions_and_podcasts_are_hidden(title: str) -> None:
    assert classify(title, ROSTER) is None
