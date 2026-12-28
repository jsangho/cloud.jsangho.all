"""헤드라인 분류 — 위클리 리포트 · PLE 리포트 · 뉴스, 그리고 **보여 주지 않을 것**.

피드에는 WWE 아닌 단체(AEW·TNA·ROH·Stardom…)와 팟캐스트·뉴스레터 광고가 절반쯤
섞여 있다(2026-12-28 실측). 이 사이트는 WWE 화면이라 그것들은 저장만 하고 숨긴다.

- **PLE 리포트**: PLE 이름 + 결과/리뷰/리포트류 낱말. 위클리보다 먼저 본다 —
  `NXT Stand & Deliver Results`는 NXT 위클리가 아니라 PLE다.
- **위클리 리포트**: Raw·SmackDown·NXT·Evolve·SNME + 같은 낱말.
- **뉴스**: 그 밖에 WWE·NXT나 명부 이름(선수·비선수)을 언급하는 제목.
- `None`: 위 어디에도 안 걸리는 것(다른 단체, 팟캐스트 광고 등).

제목만 보고 가른다 — 본문을 받지 않으므로 그게 가진 전부다.
"""

from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass

from kayfabe.domain.services.riser_reasons import mentions

#: 화면 이름 — 정규식이 걸리면 이 이름으로 묶는다.
PLE_NAMES: tuple[tuple[str, str], ...] = (
    (r"royal rumble", "Royal Rumble"),
    (r"elimination chamber", "Elimination Chamber"),
    (r"wrestlemania", "WrestleMania"),
    (r"backlash", "Backlash"),
    (r"night of champions", "Night of Champions"),
    (r"clash in \w+", "Clash"),
    (r"summerslam", "SummerSlam"),
    (r"money in the bank", "Money in the Bank"),
    (r"crown jewel", "Crown Jewel"),
    (r"survivor series", "Survivor Series"),
    (r"wrestlepalooza", "Wrestlepalooza"),
    (r"bad blood", "Bad Blood"),
    (r"king (?:and|&) queen of the ring", "King & Queen of the Ring"),
    (r"evolution", "Evolution"),
    (r"stand (?:and|&) deliver", "Stand & Deliver"),
    (r"vengeance day", "Vengeance Day"),
    (r"halloween havoc", "Halloween Havoc"),
    (r"heatwave", "Heatwave"),
    (r"worlds collide", "Worlds Collide"),
    (r"great american bash", "The Great American Bash"),
    (r"deadline", "Deadline"),
    (r"no mercy", "No Mercy"),
)

WEEKLY_SHOWS: tuple[tuple[str, str], ...] = (
    (r"saturday night'?s main event|\bsnme\b", "Saturday Night's Main Event"),
    (r"\braw\b", "Raw"),
    (r"\bsmackdown\b", "SmackDown"),
    (r"\bnxt\b", "NXT"),
    (r"\bevolve\b", "Evolve"),
)

_REPORT = re.compile(r"\b(results?|review|report|recap|grades|live coverage)\b", re.I)
_NOISE = re.compile(
    r"\b(podcast|dailycast|livecast|newsletter|back issue|post-show)\b", re.I
)
_OTHER_PROMOTION = re.compile(
    r"\b(aew|tna|roh|njpw|stardom|cmll|gcw|mlw|dynamite|collision|impact|honorclub)\b",
    re.I,
)
_WWE = re.compile(r"\b(wwe|nxt)\b", re.I)

WEEKLY = "weekly"
PLE = "ple"
NEWS = "news"


@dataclass(frozen=True)
class HeadlineClass:
    #: `weekly` · `ple` · `news`
    category: str
    #: 위클리면 쇼 이름, PLE면 대회 이름, 뉴스면 `None`.
    show: str | None


def classify(title: str, roster_names: Iterable[str]) -> HeadlineClass | None:
    if _NOISE.search(title):
        return None
    is_wwe = bool(_WWE.search(title))
    # 명부 이름이 있으면 다른 단체 이름이 같이 있어도 남긴다 — 「…Chelsea Green has
    # surgery」처럼 여러 소식을 한 줄에 묶은 제목이 있다.
    names_hit = any(mentions(name, title) for name in roster_names)
    if _OTHER_PROMOTION.search(title) and not (is_wwe or names_hit):
        return None
    if _REPORT.search(title):
        for pattern, name in PLE_NAMES:
            if re.search(pattern, title, re.I):
                return HeadlineClass(PLE, name)
        for pattern, name in WEEKLY_SHOWS:
            if re.search(pattern, title, re.I):
                return HeadlineClass(WEEKLY, name)
    if is_wwe or names_hit:
        return HeadlineClass(NEWS, None)
    return None
