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
        # 다른 단체가 나와도 무대가 WWE면 남는다
        (
            "TNA Wrestling stars to enter 40-man WWE Royal Rumble 2027: Four surprise names",
            (NEWS, None),
        ),
        (
            "WWE debut plans for Leon Slater & Xia Brookside: Could the TNA stars arrive on NXT",
            (NEWS, None),
        ),
        # 일반 낱말 impact는 단체 이름이 아니다
        (
            "WWE's Je'Von Evans Discusses Impact Of Having John Cena Believe In Him",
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
        # 2026-12-28 사용자 — "WWE 관련 뉴스만": 명부 이름·「WWE」만으로는 남기지 않는다
        "POST NEWS: Mustafa Ali in AEW, KAIRI appears & Chelsea Green has surgery",
        "MJF Is Focused On AEW But 'Never Say Never' To WWE Run",
        "Former WWE Superstar Makes ROH Debut",
        "Bayley AEW Revolution 2027 opponent plans: Two matches should she become All Elite",
        "Big Cass On 'W. Morrissey' Name In TNA",
    ],
)
def test_other_promotions_and_podcasts_are_hidden(title: str) -> None:
    assert classify(title, ROSTER) is None
