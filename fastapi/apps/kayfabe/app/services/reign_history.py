"""보드의 현 재위를 획득 이력에 남기는 규칙 (순수 함수).

## 왜 필요한가

`title_acquisitions`는 손으로 쓴 `REAL_TITLE_ACQUISITIONS`의 거울이었다 — 2026-10-07
운영 실측에서 **367행 전부 `source='real:20'`** 이었고, 보드의 현 재위 24건 중 **21건이
이력에 없었다.** 그래서 벨트 페이지의 획득 횟수가 보드보다 낡은 값을 보였다(실제 사례:
Sami Zayn의 Undisputed WWE가 2회인데 1회로 나왔다 — 9/11 재위가 보드에만 있었다).

현 챔피언이라서 빠진 게 아니다. **카탈로그에 적혔느냐**가 기준이었던 것이고, 그 기준을
보드로 옮기는 것이 여기서 하는 일이다.

## 왜 보드를 기준으로 삼는가

보드 표면은 두 곳에서 온다 — 저장된 `championship_titles`(위키 동기화가 쓴다)와
**읽을 때마다 계산되는** PLE 승계(`apply_results`, 저장되지 않는다). 두 경로에 각각
기록을 심으면 규칙이 두 벌이 된다. 렌더된 보드 하나를 받아 조정하면 **둘 다 덮인다.**

## 한계 — 이것은 스냅샷이지 로그가 아니다

보드는 벨트마다 **현 재위 하나**만 들고 있다. 두 번 돌리는 사이에 벨트가 A → B → C로
옮겨 갔다면 B는 어디에도 안 남는다. 지나간 재위를 복원하려면 위키를 다시 읽어야 하고,
그건 이 함수의 일이 아니다. **빠진 것을 채울 뿐 없는 것을 지어내지 않는다.**

## 중복은 날짜로 막는다, 문자열로 막지 않는다

카탈로그는 `"Night of Champions — June 27, 2026"`, 보드는 `won_at='2026-09-11'` +
`won_event='SmackDown'`으로 같은 사실을 다르게 적는다. 문자열로 대조하면 같은 재위가
두 번 들어간다. **양쪽을 ISO 날짜로 환산해 맞춘다** — 실측에서 카탈로그 367행이 전부
환산됐다.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from kayfabe.app.services import belt_lineage

_MONTHS = {
    name: index
    for index, name in enumerate(
        (
            "January February March April May June July August September "
            "October November December"
        ).split(),
        start=1,
    )
}
_MONTH_NAMES = {index: name for name, index in _MONTHS.items()}

#: `"Night of Champions — June 27, 2026"` 안의 날짜. 대회명은 자유 텍스트라 안 믿는다.
_FREE_TEXT_DATE = re.compile(
    r"(January|February|March|April|May|June|July|August|September|October"
    r"|November|December)\s+(\d{1,2}),\s*(\d{4})"
)
_ISO_DATE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})$")


@dataclass(frozen=True)
class BoardReign:
    """보드가 말하는 현 재위 하나 — 사람 한 명 기준(태그팀은 둘로 펴진다)."""

    competitor_name: str
    belt_name: str
    won_at: str
    """화면에 그대로 나가는 표기. `format_won_at`이 만든다."""
    won_at_date: str
    """ISO. 중복 판정은 이 값으로 한다."""


def won_at_to_date(won_at: str) -> str | None:
    """획득 표기 → ISO 날짜. 못 읽으면 `None`.

    자유 텍스트(`"Payback — June 16, 2013"`)와 ISO(`"2026-09-11"`) 둘 다 받는다 —
    카탈로그와 보드가 같은 사실을 다르게 적기 때문이다.
    """
    iso = _ISO_DATE.match(won_at.strip())
    if iso:
        return iso.group(0)
    found = _FREE_TEXT_DATE.search(won_at)
    if not found:
        return None
    month = _MONTHS[found.group(1)]
    return f"{found.group(3)}-{month:02d}-{int(found.group(2)):02d}"


def format_won_at(won_event: str | None, iso_date: str) -> str:
    """ISO + 대회명 → 카탈로그와 같은 표기.

    **새 형식을 만들지 않는다.** 벨트 상세 화면이 `won_at`을 가공 없이 찍으므로,
    보드에서 온 행만 `2026-09-11`처럼 보이면 같은 목록 안에서 두 형식이 섞인다.
    """
    parsed = _ISO_DATE.match(iso_date)
    if not parsed:
        return iso_date
    year, month, day = (int(part) for part in parsed.groups())
    stamp = f"{_MONTH_NAMES[month]} {day}, {year}"
    event = (won_event or "").strip()
    return f"{event} — {stamp}" if event else stamp


@dataclass(frozen=True)
class ExistingReign:
    """이미 이력에 있는 행. 벨트 이름은 옛 이름일 수 있다."""

    competitor_name: str
    belt_name: str
    won_at: str


def _key(competitor_name: str, belt_name: str, iso_date: str) -> tuple[str, str, str]:
    """중복 판정 키. **벨트는 계보로 접는다** — 옛 이름과 현 이름이 같은 재위다."""
    return (
        competitor_name.strip(),
        belt_lineage.resolve_belt(belt_name) or belt_name,
        iso_date,
    )


def missing_board_reigns(
    *,
    board: list[BoardReign],
    existing: list[ExistingReign],
) -> list[BoardReign]:
    """보드에는 있고 이력에는 없는 재위.

    **날짜를 못 읽은 보드 재위는 내보내지 않는다.** 중복을 막을 키가 없으니 넣으면
    돌릴 때마다 쌓인다 — 빠뜨리는 쪽이 중복보다 고치기 쉽다.
    """
    seen = {
        _key(row.competitor_name, row.belt_name, date)
        for row in existing
        if (date := won_at_to_date(row.won_at)) is not None
    }
    out: list[BoardReign] = []
    for reign in board:
        key = _key(reign.competitor_name, reign.belt_name, reign.won_at_date)
        if key in seen:
            continue
        seen.add(key)  # 같은 실행 안에서도 두 번 넣지 않는다
        out.append(reign)
    return out


# ---------------------------------------------------------------- 위키 역대 재위 + 이력
#
# 2026-12-30 사용자 — 「카멜로 헤이스 US 챔피언십 획득했었는데 표시가 안 보여. 다 맞춰줘」.
#
# `title_acquisitions`는 손으로 쓴 카탈로그 + 보드 스냅샷이라 **지나간 재위가 빠지고**
# (Carmelo Hayes의 US 2025-12-19 · NXT · NXT North American 둘), **방어전이 획득으로
# 적힌 행**도 있다(The Miz의 `WWE Championship · WrestleMania 27`은 방어였다 — 실제
# 획득은 2010-11-22 Raw 캐시인). 위키 역대 재위(`title_reigns`)가 정본을 갖고 있다.
#
# 그래서 **읽을 때 합친다** — 이력 표를 고쳐 쓰지 않는다. 카탈로그를 다시 적재해도 틀린
# 행이 돌아오지 않고, 위키 재위를 다시 받으면 그대로 따라온다.
#
#     위키 재위가 있는 벨트   위키 재위 전부 + 보드·경기에서 온 최근 행(위키에 아직 없는 것)
#                             카탈로그 행은 버린다 — 위키가 대신한다
#     그 밖의 벨트(폐지 등)    이력 행 그대로

#: 팀 표기 안의 구성원. `The Vision (Austin Theory and Logan Paul/Bron Breakker)`.
_TEAM_MEMBERS = re.compile(r"\(([^()]*)\)\s*$")
#: 구성원 구분 — 쉼표 · `and` · `&` · 프리버드 규칙의 `/`.
_MEMBER_SEPARATOR = re.compile(r"\s*(?:,|\band\b|&|/)\s*", re.IGNORECASE)

#: 보드·경기 행과 위키 재위가 이 안쪽 날짜면 같은 재위다(테이프 딜레이로 하루~며칠 어긋난다).
SAME_REIGN_TOLERANCE_DAYS = 10

#: 같은 이름을 쓴 **다른 벨트** — 카탈로그 행의 날짜가 이 날보다 앞이면 옛 벨트다.
#: (이름, 이 날부터 지금 벨트, 그 전이면 이 계보). 2026-12-30 위키 역대 재위로 확인했다:
#: - 지금의 World Heavyweight는 2023년에 새로 만든 벨트고, 2002~2013년 것은 별개다.
#: - 지금의 World Tag Team은 2024-04-06에 그 이름을 물려받았다. 그 전 이름은 1971~2010
#:   옛 벨트다.
#: - WWE Tag Team은 2016-09-11 전이면 2002년 계보, 즉 지금의 World Tag Team이다
#:   (Rey Mysterio 2002~2005 재위가 `List of World Tag Team Champions (WWE)`에 있다).
_REUSED_NAMES: dict[str, tuple[str, str]] = {
    "World Heavyweight Championship": (
        "2023-04-24",
        "World Heavyweight Championship (2002–2013)",
    ),
    "World Tag Team Championship": (
        "2024-04-06",
        "World Tag Team Championship (1971–2010)",
    ),
    "WWE Tag Team Championship": ("2016-09-11", "World Tag Team Championship"),
}


def lineage_key(belt_name: str, iso_date: str | None) -> str:
    """중복·대체 판정에 쓰는 계보 열쇠. 화면 표기는 바꾸지 않는다.

    폐지된 벨트(`belt_lineage`가 모르는 이름)는 자기 이름이 열쇠다 — 위키 역대 재위도
    같은 이름으로 들어 있다(`wiki_title_history.RETIRED_HISTORY_ARTICLES`).
    """
    reused = _REUSED_NAMES.get(belt_name)
    if reused is not None and iso_date is not None and iso_date < reused[0]:
        belt_name = reused[1]
    if belt_name == "Universal Championship":
        return belt_name  # 위키가 따로 센다 — 계보표는 집계용으로만 합친다
    return belt_lineage.resolve_belt(belt_name) or belt_name


@dataclass(frozen=True)
class WikiReign:
    """`title_reigns` 한 행 중 이 규칙이 읽는 칸."""

    belt_name: str
    champion: str
    won_on: str | None
    """ISO. 위키가 날짜를 비운 행은 `None` — 앞 재위로 채운다(`_fill_dates`)."""
    event: str | None
    days: int | None = None
    is_vacancy: bool = False


@dataclass(frozen=True)
class AcquisitionRecord:
    """화면이 읽는 획득 한 건 — 이력 표의 행이거나 위키 재위에서 편 것."""

    competitor_name: str
    belt_name: str
    won_at: str
    source: str
    won_at_slug: str | None = None
    match_key: str | None = None


def champion_people(champion: str) -> list[str]:
    """재위 표기 → 사람 이름들.

    `Carmelo Hayes` → 한 명 · `Penta and Je'Von Evans` → 두 명 ·
    `The Vision (Austin Theory and Logan Paul/Bron Breakker)` → 괄호 안 세 명(팀 이름은 뺀다).
    """
    text = champion.strip()
    inner = _TEAM_MEMBERS.search(text)
    if inner:
        text = inner.group(1)
    return [p.strip() for p in _MEMBER_SEPARATOR.split(text) if p.strip()]


def _ordinal(iso: str | None) -> int | None:
    if not iso:
        return None
    parsed = _ISO_DATE.match(iso)
    if not parsed:
        return None
    from datetime import date

    return date(*(int(part) for part in parsed.groups())).toordinal()


def _fill_dates(reigns: list[WikiReign]) -> list[WikiReign]:
    """날짜 빈 재위 = 바로 앞 행(같은 벨트, 공석 포함)의 날짜 + 보유 일수.

    2026-12-30 운영 실측 날짜 빈 재위 3건(The Miz·R-Truth WrestleMania XL 등)이 전부
    이렇게 채워졌다. 앞 행이 없거나 일수가 없으면 비운 채 둔다 — 지어내지 않는다.
    """
    from datetime import date, timedelta

    out: list[WikiReign] = []
    for reign in reigns:
        prev = out[-1] if out and out[-1].belt_name == reign.belt_name else None
        if (
            reign.won_on is None
            and prev is not None
            and prev.won_on
            and prev.days is not None
            and _ISO_DATE.match(prev.won_on)
        ):
            start = date.fromisoformat(prev.won_on) + timedelta(days=prev.days)
            reign = WikiReign(
                belt_name=reign.belt_name,
                champion=reign.champion,
                won_on=start.isoformat(),
                event=reign.event,
                days=reign.days,
                is_vacancy=reign.is_vacancy,
            )
        out.append(reign)
    return out


def _fold(name: str) -> str:
    return " ".join(name.split()).casefold()


def merge_title_history(
    *,
    acquisitions: list[AcquisitionRecord],
    reigns: list[WikiReign],
    roster: dict[str, str],
) -> list[AcquisitionRecord]:
    """이력 행과 위키 역대 재위를 하나로 — 규칙은 위 머리말.

    `roster`는 접은 이름(링네임·다른 링네임) → `wrestlers.name`. 재위 표기는 그 시절
    이름이라(`Stardust`) 명부 이름으로 바꿔 적는다.

    **위키 재위는 명부 선수와 이력에 이미 있던 사람만 편다.** 벨트 통계·벨트 상세가
    같은 목록을 읽으므로, 위키 전체(레전드 수백 명)를 펴면 보유자 순위가 다른 화면이
    된다 — 레전드의 재위는 벨트 페이지 「역대 재위」가 이미 보인다.

    카탈로그 행은 **그 계보(`lineage_key`)의 위키 이력이 시작된 날 이후**일 때 버린다.
    """
    history_start: dict[str, int] = {}
    wiki: list[AcquisitionRecord] = []
    by_person: dict[tuple[str, str], list[int]] = {}
    known = {_fold(row.competitor_name) for row in acquisitions} | set(roster)
    for reign in _fill_dates(reigns):
        if reign.is_vacancy:
            continue
        belt = lineage_key(reign.belt_name, None)
        day = _ordinal(reign.won_on)
        if day is not None:
            history_start[belt] = min(history_start.get(belt, day), day)
        for person in champion_people(reign.champion):
            if _fold(person) not in known:
                continue
            name = roster.get(_fold(person), person)
            wiki.append(
                AcquisitionRecord(
                    competitor_name=name,
                    belt_name=reign.belt_name,
                    won_at=format_won_at(reign.event, reign.won_on)
                    if reign.won_on
                    else (reign.event or ""),
                    source="wiki",
                )
            )
            if day is not None:
                by_person.setdefault((_fold(name), belt), []).append(day)

    kept: list[AcquisitionRecord] = []
    for row in acquisitions:
        iso = won_at_to_date(row.won_at)
        day = _ordinal(iso)
        belt = lineage_key(row.belt_name, iso)
        start = history_start.get(belt)
        if start is None:
            kept.append(row)  # 위키 역대 재위가 없는 벨트(크라운 주얼 등)
            continue
        if row.source.startswith("real"):
            if day is None or day >= start:
                continue  # 위키가 대신한다
            kept.append(row)
            continue
        days = by_person.get((_fold(row.competitor_name), belt), [])
        if day is not None and any(
            abs(d - day) <= SAME_REIGN_TOLERANCE_DAYS for d in days
        ):
            continue  # 위키에 이미 있는 재위
        kept.append(row)
    return wiki + kept
