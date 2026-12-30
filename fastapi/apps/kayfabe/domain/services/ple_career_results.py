"""역대 PLE 결과표에서 **선수별 승패**를 읽는 **순수 파서** (2026-12-30).

입력은 위키 **원문** 위키텍스트다 — `reduce_markup`을 거친 본문은 쓸 수 없다. 그 함수가
링크 대괄호를 풀어 **표시 이름**만 남기는데, 이 파서는 **링크가 가리키는 문서**로 사람을
가린다. 표시 이름은 시대마다 다르지만(`[[Cody Rhodes|Stardust]]`) 문서는 한 사람이다.

읽는 것은 둘이다.

1. **대회 목록** — `List of WWE pay-per-view and livestreaming supercards`의
   `Past events` 절. 연도 절(`====2005====`) 아래 표 행마다 대회 문서 링크를 하나 뽑는다.
2. **결과표** — 대회 문서의 `{{Pro wrestling results table}}`. `matchN`이 경기 한 줄이다.

## 경기 한 줄을 읽는 규칙

    [[A-Town Down Under]] ([[Austin Theory]] and [[Grayson Waller]]) defeated
    [[The Judgment Day]] ([[Finn Bálor]] and [[Damian Priest]]) (c) by [[pinfall]]

- `defeated` 앞이 이긴 쪽, 뒤가 진 쪽이다. 진 쪽은 맨 바깥의 ` by ` · ` to ` 같은 말에서
  끊는다 — 그 뒤는 결정 방식이다(`by retrieving the [[SmackDown Tag Team Championship]]`).
- **팀 이름은 세지 않는다.** 링크 바로 뒤에 괄호가 오면 팀이고, 괄호 안 링크가 사람이다.
  괄호 없이 팀 링크만 있으면(`[[The Usos]] defeated ...`) 그 경기의 선수는 못 센다 —
  팀원을 짐작하지 않는다.
- `(with ...)`는 세컨드다. 경기를 뛰지 않았으므로 지운다. `(c)`도 지운다.
- `defeated`가 없는 줄 중 **무승부·무효**(`vs. ... ended in a no contest`)는 참가자 모두
  무승부로 센다. 그 밖(로열럼블 `won by last eliminating`)은 **세지 않는다** — 줄에
  참가자가 다 적혀 있지 않아 진 사람을 알 수 없고, 이긴 사람만 세면 승률이 부푼다.
- `noteN`이 다크·힛(`dark` · `heat`)인 경기는 방송이 아니라 뺀다. 프리쇼는 센다.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

#: 목록에 있지만 세지 않는 것 — 하프타임 특집과 다른 단체 대회.
#:
#: **Saturday/Sunday Night's Main Event는 센다**(2026-12-30 사용자 결정 — 「위클리보다는
#: 위니까」). 지상파 특집이라 엄밀히는 PLE가 아니지만 주간 방송보다 격이 높은 대회다.
_NOT_PLE_PREFIXES = (
    "Halftime Heat",
    "Evolve ",
)

#: 방송되지 않은 경기 표시.
_UNAIRED_NOTES = ("dark", "heat")

_YEAR_HEADING = re.compile(r"^={3,5}\s*(\d{4})\s*={3,5}\s*$", re.MULTILINE)
_CELL_ATTRS = re.compile(r'^\s*(?:[a-zA-Z-]+\s*=\s*"[^"]*"\s*)+\|(?!\|)')
#: 이름이 둘이다 — `Professional wrestling results table`로 쓴 대회가 셋 있었다(2026-12-30
#: 실측: NXT TakeOver: Respect · Starrcade 2019 · Smackville). 짧은 이름만 찾아 통째로 빠졌다.
_RESULTS_TEMPLATE = re.compile(
    r"\{\{\s*pro(?:fessional)?\s+wrestling\s+results\s+table", re.I
)
_REF_PAIRED = re.compile(r"<ref[^>/]*>.*?</ref>", re.DOTALL | re.IGNORECASE)
_REF_SELF = re.compile(r"<ref[^>]*/\s*>", re.IGNORECASE)
_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
_HTML_TAG = re.compile(r"</?[a-zA-Z][^>]*>")
_DROP_TEMPLATES = re.compile(
    r"^\s*(efn|refn|sfn|cn|citation needed|ref|r|small|smaller|sup)\s*(\||$)", re.I
)
_DEFEATED = re.compile(r"\s+defeated\s+")
#: 진 쪽 이름이 끝나는 자리. 맨 바깥(링크·괄호 밖)에서만 본다.
_LOSER_END = re.compile(
    r"\s+(?:by|to|in|via|after|when|and\s+won|and\s+retained|for)\s+|\s*[,;]?\s*$"
)
_DRAW_WORDS = re.compile(r"draw|no contest|double|ended in|went to", re.I)
_VS = re.compile(r"\s+vs\.?\s+", re.I)
_C_MARK = re.compile(r"\(\s*c\s*\)", re.I)
_ESCORT_OPEN = re.compile(r"\(\s*(?:with|w/|accompanied by)\s", re.I)


@dataclass(frozen=True)
class PleEventRef:
    """목록의 대회 하나 — 문서 제목과 그 대회가 열린 해."""

    title: str
    year: int


@dataclass(frozen=True)
class CareerMatch:
    """결과표 한 줄. 이름은 **링크 대상 문서 제목**이다(리다이렉트 미해결)."""

    #: 대회 안에서 유일한 열쇠 — 표 번호와 경기 번호(`t2m5`). 두 밤 대회는 표가 둘이다.
    key: str
    winners: tuple[str, ...] = ()
    losers: tuple[str, ...] = ()
    #: 무승부·무효 경기의 참가자. 이 칸이 차 있으면 앞의 둘은 비어 있다.
    drawn: tuple[str, ...] = ()

    @property
    def people(self) -> tuple[str, ...]:
        return self.winners + self.losers + self.drawn


# ---------------------------------------------------------------- 대회 목록


def parse_ple_event_list(wikitext: str) -> list[PleEventRef]:
    """목록 문서 원문 → 지난 대회들. 순서는 문서 순서이고 제목이 겹치면 처음 것만 둔다."""
    start = wikitext.find("==Past events==")
    if start < 0:
        return []
    end = re.search(r"^==[^=].*==\s*$", wikitext[start + 15 :], re.MULTILINE)
    past = wikitext[start : start + 15 + end.start()] if end else wikitext[start:]

    found: list[PleEventRef] = []
    seen: set[str] = set()
    year: int | None = None
    # 연도 제목과 표 행을 문서 순서대로 훑는다.
    pieces = _YEAR_HEADING.split(past)
    # split 결과: [머리, 연도, 본문, 연도, 본문, ...]
    for i in range(1, len(pieces) - 1, 2):
        year = int(pieces[i])
        for title in _event_titles(pieces[i + 1]):
            if title in seen or title.startswith(_NOT_PLE_PREFIXES):
                continue
            seen.add(title)
            found.append(PleEventRef(title=title, year=year))
    return found


_SNME_ROW = re.compile(
    r"^!\s*scope=\"?row\"?\s*\|\s*\[\[(Saturday Night's Main Event [IVXLC]+)(?:\|[^\]]*)?\]\]"
    r"(?P<rest>.*?)(?=^!\s*scope=\"?row|\Z)",
    re.MULTILINE | re.DOTALL,
)
_YEAR_IN_DATE = re.compile(r"\b(19|20)\d{2}\b")


def parse_snme_episode_list(wikitext: str) -> list[PleEventRef]:
    """`Saturday Night's Main Event` 문서 「Events」 표 → 회차들(2026-12-30).

    PLE 목록 문서에는 2024년 부활 뒤 회차만 있다 — 1985~2008년 서른여섯 회차는 이 표에만
    있다. 해는 **방영일**(둘째 날짜)로 센다. 방영일 칸이 비면 녹화일로.
    """
    found: list[PleEventRef] = []
    for row in _SNME_ROW.finditer(wikitext):
        years = [m.group(0) for m in _YEAR_IN_DATE.finditer(row.group("rest"))][:2]
        if years:
            found.append(PleEventRef(title=row.group(1), year=int(years[-1])))
    return found


def _event_titles(block: str) -> list[str]:
    titles: list[str] = []
    for row in re.split(r"\n\|-[^\n]*", block):
        cells = _row_cells(row)
        # 첫 칸이 날짜, 둘째 칸이 대회다. 날짜가 rowspan으로 위 행에 묶이면 대회가 첫 칸이다.
        for cell in cells[:2]:
            if cell.startswith("[["):
                target = _link_target(cell[2 : cell.find("]]")])
                if target:
                    titles.append(target)
                break
    return titles


def _row_cells(row: str) -> list[str]:
    cells: list[str] = []
    for line in row.split("\n"):
        if not line.startswith("|") or line.startswith(("|}", "|-", "|+")):
            continue
        for part in line[1:].split("||"):
            cells.append(_CELL_ATTRS.sub("", part, count=1).strip())
    return cells


# ---------------------------------------------------------------- 결과표


def parse_results_tables(wikitext: str) -> list[CareerMatch]:
    """대회 문서(또는 그 절) 원문 → 경기들. 결과표가 없으면 빈 목록."""
    matches: list[CareerMatch] = []
    for table_no, body in enumerate(_results_templates(wikitext), start=1):
        params = _template_params(body)
        numbers = sorted(
            int(k[5:]) for k in params if k.startswith("match") and k[5:].isdigit()
        )
        for n in numbers:
            note = params.get(f"note{n}", "").casefold()
            if any(word in note for word in _UNAIRED_NOTES):
                continue
            match = parse_match_line(params[f"match{n}"], key=f"t{table_no}m{n}")
            if match is not None and match.people:
                matches.append(match)
    return matches


def parse_match_line(raw: str, *, key: str) -> CareerMatch | None:
    """경기 한 줄 → 이긴 쪽·진 쪽. 셀 수 없는 줄이면 `None`."""
    text = _clean(raw)
    split = _top_level_search(_DEFEATED, text)
    if split is not None:
        winners_text = text[: split[0]]
        rest = text[split[1] :]
        end = _top_level_search(_LOSER_END, rest)
        losers_text = rest[: end[0]] if end else rest
        winners = _people(winners_text)
        losers = tuple(p for p in _people(losers_text) if p not in winners)
        if not winners or not losers:
            return None
        return CareerMatch(key=key, winners=winners, losers=losers)

    if _top_level_search(_VS, text) is not None and _DRAW_WORDS.search(text):
        head = text
        end = _top_level_search(re.compile(r"\s+(?:ended|went|fought)\s+"), text)
        if end is not None:
            head = text[: end[0]]
        drawn = _people(head)
        if len(drawn) >= 2:
            return CareerMatch(key=key, drawn=drawn)
    return None


def _results_templates(wikitext: str) -> list[str]:
    bodies: list[str] = []
    for m in _RESULTS_TEMPLATE.finditer(wikitext):
        end = _closing_braces(wikitext, m.start())
        if end is not None:
            bodies.append(wikitext[m.end() : end - 2])
    return bodies


def _closing_braces(text: str, start: int) -> int | None:
    """`start`의 `{{`와 짝인 `}}` 바로 뒤 위치."""
    depth = 0
    i = start
    while i < len(text) - 1:
        pair = text[i : i + 2]
        if pair == "{{":
            depth += 1
            i += 2
        elif pair == "}}":
            depth -= 1
            i += 2
            if depth == 0:
                return i
        else:
            i += 1
    return None


def _template_params(body: str) -> dict[str, str]:
    """`|key = value` 목록. 링크·중첩 템플릿 안의 `|`는 나누지 않는다."""
    params: dict[str, str] = {}
    for part in _split_top_level(body, "|")[1:]:
        if "=" not in part:
            continue
        name, value = part.split("=", 1)
        params[name.strip().casefold()] = value.strip()
    return params


def _split_top_level(text: str, sep: str) -> list[str]:
    parts: list[str] = []
    depth = 0
    current: list[str] = []
    i = 0
    while i < len(text):
        pair = text[i : i + 2]
        if pair in ("{{", "[["):
            depth += 1
            current.append(pair)
            i += 2
            continue
        if pair in ("}}", "]]"):
            depth -= 1
            current.append(pair)
            i += 2
            continue
        if depth == 0 and text[i] == sep:
            parts.append("".join(current))
            current = []
        else:
            current.append(text[i])
        i += 1
    parts.append("".join(current))
    return parts


def _clean(raw: str) -> str:
    text = _COMMENT.sub("", raw)
    text = _REF_PAIRED.sub("", text)
    text = _REF_SELF.sub("", text)
    text = _strip_templates(text)
    text = _HTML_TAG.sub(" ", text)
    text = text.replace("'''", "").replace("''", "")
    text = _C_MARK.sub("", text)
    text = _drop_escorts(text)
    return re.sub(r"\s+", " ", text).strip()


def _strip_templates(text: str) -> str:
    """각주성 템플릿은 지우고, 나머지(`{{nowrap|...}}`)는 인자만 남긴다."""
    while True:
        start = text.find("{{")
        if start < 0:
            return text
        end = _closing_braces(text, start)
        if end is None:
            return text[:start]
        inner = text[start + 2 : end - 2]
        if _DROP_TEMPLATES.match(inner):
            replacement = ""
        else:
            args = _split_top_level(inner, "|")[1:]
            replacement = " ".join(a for a in args if "=" not in a.split("[[")[0])
        text = text[:start] + replacement + text[end:]


def _drop_escorts(text: str) -> str:
    """`(with ...)` 괄호를 통째로 지운다. 괄호 안 괄호도 함께 간다."""
    while True:
        m = _ESCORT_OPEN.search(text)
        if m is None:
            return text
        depth = 0
        for i in range(m.start(), len(text)):
            if text[i] == "(":
                depth += 1
            elif text[i] == ")":
                depth -= 1
                if depth == 0:
                    text = text[: m.start()] + text[i + 1 :]
                    break
        else:
            return text[: m.start()]


def _top_level_search(pattern: re.Pattern[str], text: str) -> tuple[int, int] | None:
    """링크·괄호 밖에서 처음 맞는 자리."""
    blocked = _nesting_mask(text)
    for m in pattern.finditer(text):
        if m.start() >= len(text) or not blocked[m.start()]:
            return m.start(), m.end()
    return None


def _nesting_mask(text: str) -> list[bool]:
    mask = [False] * len(text)
    link = paren = 0
    i = 0
    while i < len(text):
        if text.startswith("[[", i):
            link += 1
        elif text.startswith("]]", i) and link:
            mask[i] = mask[i + 1] = True
            link -= 1
            i += 2
            continue
        elif text[i] == "(" and not link:
            paren += 1
        elif text[i] == ")" and paren and not link:
            mask[i] = True
            paren -= 1
            i += 1
            continue
        mask[i] = bool(link or paren)
        i += 1
    return mask


#: 사람이 아닌 링크 — 브랜드 문서와 벨트·챔피언 문서. 2026-12-30 실측: 챔피언끼리 붙는
#: 경기는 `[[Baron Corbin]] ([[WWE United States Championship|SmackDown's United States
#: Champion]])`, 브랜드 대항전은 `... ([[Raw (WWE brand)|Raw]])`로 적힌다.
_NON_PERSON = re.compile(
    r"\((?:WWE|WWF) brand\)$|Championship|Champions?$|^(?:Raw|SmackDown|NXT|ECW)$",
    # `[[Interim championship]]`·`[[Lineal championship]]` 같은 용어 문서는 소문자다.
    re.I,
)
_TOKEN = re.compile(r"\x00(\d+)\x00")
_GROUP = re.compile(r"\(([^()]*)\)")


def _is_person(target: str) -> bool:
    return not _NON_PERSON.search(target)


def _people(side: str) -> tuple[str, ...]:
    """한쪽 편의 사람 링크들.

    1. 링크를 자리표시자로 바꾼다 — 링크 대상 안의 괄호(`Raw (WWE brand)`)를 세지 않게.
    2. **사람 링크가 하나도 없는 괄호는 설명이라 걷어 낸다** — 「벨트·브랜드」 설명 괄호가
       선수 이름 뒤에 붙으면 아래 3의 규칙이 그 선수를 팀으로 오인해 버렸다(2026-12-30
       Survivor Series 2017에서 Baron Corbin·The Miz·Charlotte Flair·Alexa Bliss·
       Brock Lesnar·AJ Styles가 전부 빠져 있었다).
    3. 바로 뒤에 괄호가 붙은 링크는 팀이라 빼고(겹친 팀 포함), 괄호 안 멤버를 센다.
    """
    targets: list[str | None] = []

    def stash(m: re.Match[str]) -> str:
        targets.append(_link_target(m.group(1)))
        return f"\x00{len(targets) - 1}\x00"

    text = re.sub(r"\[\[(.*?)\]\]", stash, side)

    def has_person(chunk: str) -> bool:
        return any(
            (t := targets[int(i)]) is not None and _is_person(t)
            for i in _TOKEN.findall(chunk)
        )

    while True:
        stripped = _GROUP.sub(
            lambda m: m.group(0) if has_person(m.group(1)) else "", text
        )
        # 가장 안쪽 괄호부터 걷어 내므로, 바깥 괄호가 설명만 남으면 다음 바퀴에 걷힌다.
        if stripped == text:
            break
        text = stripped

    found: list[str] = []
    paren = 0
    i = 0
    while i < len(text):
        token = _TOKEN.match(text, i)
        if token:
            target = targets[int(token.group(1))]
            end = token.end()
            # 설명 괄호는 위에서 걷었으니 남은 괄호는 멤버다 — **깊이와 무관하게** 팀이다
            # (`[[The Bloodline]] ([[Roman Reigns]], [[The Usos]] ([[Jey Uso]] and ...))`).
            is_team = text[end:].lstrip().startswith("(")
            if target and _is_person(target) and not is_team and target not in found:
                found.append(target)
            i = end
            continue
        if text[i] == "(":
            paren += 1
        elif text[i] == ")" and paren:
            paren -= 1
        i += 1
    return tuple(found)


def _link_target(inner: str) -> str | None:
    target = inner.split("|", 1)[0].split("#", 1)[0].replace("_", " ").strip()
    if not target or ":" in target.split(" ", 1)[0]:
        # `File:` · `Category:` 같은 이름공간 링크는 사람이 아니다.
        return None
    return target[0].upper() + target[1:]


# ---------------------------------------------------------------- 집계


@dataclass(frozen=True)
class YearRecord:
    """한 해의 PLE 전적. 무승부·무효는 승률 분모에 넣지 않는다."""

    year: int
    wins: int = 0
    losses: int = 0
    draws: int = 0

    @property
    def matches(self) -> int:
        return self.wins + self.losses + self.draws

    @property
    def win_rate(self) -> float | None:
        decided = self.wins + self.losses
        return round(self.wins / decided, 4) if decided else None


def career_total(years: list[YearRecord]) -> YearRecord:
    """연도별 전적의 합. `year`는 0이다 — 해가 아니라 통산이라는 뜻이다."""
    return YearRecord(
        year=0,
        wins=sum(y.wins for y in years),
        losses=sum(y.losses for y in years),
        draws=sum(y.draws for y in years),
    )


# ---------------------------------------------------------------- 주최 단체
#
# 2026-12-30 사용자 — 「WWE 관련 기록만 필요해」. 목록 문서에는 WWE가 제작만 맡은 AAA
# 대회(Triplemanía XXXIII · Guerra de Titanes 2025 · Ola de Calor)도 들어 있다. 정보 상자
# `promotion` 칸에 **처음 적힌 단체**가 주최다 — AAA 대회는 `AAA<br>WWE`, 공동 주최
# Worlds Collide는 `WWE<br>AAA`로 적힌다(2026-12-30 실측). 첫 단체가 WWE 계열이 아니면 뺀다.

_PROMOTION_FIELD = re.compile(
    r"^\s*\|\s*promotion\s*=\s*(.*)$", re.MULTILINE | re.IGNORECASE
)
_WWE_NAMES = frozenset(
    {
        "wwe",
        "world wrestling entertainment",
        "world wrestling federation",
        "wwf",
        "world wide wrestling federation",
        "wwwf",
    }
)


def is_wwe_promoted(lead_wikitext: str) -> bool:
    """대회 문서 머리(정보 상자) → WWE가 주최했나.

    **칸이 없거나 못 읽으면 참이다** — 목록 문서가 이미 WWE 대회 목록이므로, 모르는
    것을 빼면 진짜 WWE 대회를 잃는다. 빼는 것은 다른 단체가 먼저 적힌 경우뿐이다.
    """
    field = _PROMOTION_FIELD.search(lead_wikitext)
    if field is None:
        return True
    value = re.split(r"<br\s*/?>|\{\{|\n", field.group(1), maxsplit=1)[0]
    link = re.search(r"\[\[([^\]|#]+)", value)
    first = (link.group(1) if link else value).strip().strip("'").casefold()
    if not first:
        return True
    return first in _WWE_NAMES


# ---------------------------------------------------------------- 경기 목록 (연도 팝업)


@dataclass(frozen=True)
class MatchSide:
    """한 경기의 한 사람. `wrestler_name`은 명부에 이어진 사람만 있다(링크용)."""

    article_title: str
    outcome: str
    wrestler_name: str | None = None

    @property
    def display_name(self) -> str:
        return self.wrestler_name or display_title(self.article_title)


@dataclass(frozen=True)
class CareerMatchEntry:
    """그해 PLE 한 경기 — 이 선수의 결과와 그 경기에 나온 모든 사람."""

    event_title: str
    match_key: str
    outcome: str
    people: tuple[MatchSide, ...]


_DISAMBIGUATION = re.compile(r"\s*\([^()]*\)$")


def display_title(article_title: str) -> str:
    """`Gunther (wrestler)` → `Gunther`. 위키 문서 제목의 구별용 괄호를 뗀다."""
    return _DISAMBIGUATION.sub("", article_title) or article_title


def match_order(key: str) -> tuple[int, int]:
    """`t1m10` → `(1, 10)` — 문자열로 정렬하면 m10이 m2 앞에 온다."""
    m = re.fullmatch(r"t(\d+)m(\d+)", key)
    return (int(m.group(1)), int(m.group(2))) if m else (0, 0)
