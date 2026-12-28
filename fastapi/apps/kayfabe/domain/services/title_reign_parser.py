"""위키 타이틀 이력 표(`{{PWtitlereign}}`)를 읽는 **순수 파서**.

입력은 `reduce_markup`을 거친 절 본문이다 — 링크와 각주는 이미 풀려 있고 템플릿은
남아 있다. 같은 템플릿이 두 이름으로 쓰인다(실측 2026-12-28, 벨트 20개 문서):

    {{PWtitlereign ...}}
    {{Professional wrestling title history middle ...}}

## 읽는 행은 둘이다

- **재위** — `type`이 없는 행.
- **공석** — `type = vacated`. 그날부터 챔피언이 없다.

`type = promotion`(브랜드·단체 구분 머리줄) 같은 나머지는 건너뛴다.

## 모르는 것은 비워 둔다

1960~80년대 재위는 `{{dts|1963|04}}`처럼 **날이 없는** 경우가 있다. 날짜를 1일로
지어내지 않고 `won_on`을 비운다. 보유 일수도 시작·끝 날짜가 다 있을 때만 계산한다.
**지금 재위**는 끝 날짜가 없다(`{{age in days|August 14, 2026}}+`) — 일수는 읽는
쪽이 오늘 기준으로 센다. 저장하면 하루 지나 틀린 값이 된다.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, datetime

_HEAD = re.compile(
    r"\{\{\s*(?:PWtitlereign|Professional wrestling title history middle)\b",
    re.IGNORECASE,
)
_INNER = re.compile(r"\{\{([^{}]*)\}\}")
_BR = re.compile(r"<br\s*/?>", re.IGNORECASE)
_TAGS = re.compile(r"<[^>]+>")
_SPACE = re.compile(r"\s+")
_LEADING_INT = re.compile(r"^\s*(\d+)")
#: 아직 안 열린 경기를 미리 적어 둔 행(`champion = TBD`, 날짜는 미래). 재위가 아니다.
_PLACEHOLDER = frozenset({"tbd", "tba", "to be determined", "to be announced"})
#: `type` 대신 챔피언 칸에 공석을 적는 문서도 있다.
_VACANT_NAMES = frozenset({"vacant", "vacated"})


@dataclass(frozen=True)
class WikiReign:
    """이력 표 한 행."""

    #: 문서 안 순서(0부터). 계보 번호가 비는 공석 행도 자리를 가진다.
    order: int
    #: 계보 번호(`number`). 공석 행은 `None`이다.
    lineage_number: int | None
    #: 공석이면 `None`. 태그팀은 `The MFTs (Tama Tonga and Talla Tonga)` 꼴이다.
    champion: str | None
    #: 공석 행이면 참.
    is_vacancy: bool
    #: 그 챔피언의 몇 번째 재위인가(`reign`). 공석·모름은 `None`.
    reign_number: int | None
    #: 재위는 획득일, 공석은 공석이 된 날. 날이 없는 옛 기록은 `None`.
    won_on: date | None
    #: 끝난 재위의 보유 일수. 지금 재위·모름은 `None`.
    days_held: int | None
    #: 끝 날짜가 없는 행 — 지금 재위(또는 지금 공석).
    is_current: bool
    event: str | None
    location: str | None


def parse_title_reigns(section_text: str) -> tuple[WikiReign, ...]:
    """절 본문 → 이력 행들(문서 순서)."""
    rows: list[WikiReign] = []
    for block in _blocks(section_text or ""):
        fields = _fields(block)
        kind = fields.get("type", "").strip().casefold()
        if kind and kind != "vacated":
            continue
        champion_text = _plain(fields.get("champion", ""))
        if champion_text.casefold() in _PLACEHOLDER:
            continue
        is_vacancy = kind == "vacated" or champion_text.casefold() in _VACANT_NAMES
        won_on = _date_of(fields.get("date", ""))
        days_held, is_current = _days_of(fields.get("days", ""))
        if is_vacancy:
            # 공석 행에는 `days`가 없다. 지금 공석인지는 뒤에 재위가 오는지로 정한다.
            is_current = False
        rows.append(
            WikiReign(
                order=len(rows),
                lineage_number=None
                if is_vacancy
                else _int_of(fields.get("number", "")),
                champion=None if is_vacancy else (champion_text or None),
                is_vacancy=is_vacancy,
                reign_number=None if is_vacancy else _int_of(fields.get("reign", "")),
                won_on=won_on,
                days_held=days_held,
                is_current=is_current,
                event=_plain(fields.get("event", "")) or None,
                location=_plain(fields.get("location", "")) or None,
            )
        )
    if rows and rows[-1].is_vacancy:
        last = rows[-1]
        rows[-1] = WikiReign(**{**last.__dict__, "is_current": True})
    return tuple(rows)


def agrees_with_board(
    reigns: tuple[WikiReign, ...],
    board_won_on: date | None,
    board_names: tuple[str, ...],
) -> bool:
    """이력의 마지막 행이 **지금 보드와 같은 재위인가.** 날짜와 이름이 둘 다 맞아야 한다.

    날짜만 보면 놓치는 경우가 실제로 있었다(2026-12-28 · ID 여자): 같은 날 다른
    선수가 이력 문서에 적혀 있었다. 이름만 보면 옛 계보 문서(같은 이름의 폐지된
    벨트)를 집어도 통과할 수 있다. 그래서 둘 다 본다.

    이름은 느슨하게 본다 — 보드 이름 하나라도 위키 챔피언 글자에 들어 있으면 같다
    (위키는 `The MFTs (Tama Tonga and Talla Tonga)`처럼 팀명과 멤버를 함께 적는다).
    공석이면 보드에 이름이 없어야 한다.
    """
    if not reigns or board_won_on is None:
        return False
    last = reigns[-1]
    if last.won_on != board_won_on:
        return False
    if last.is_vacancy:
        return not board_names
    text = (last.champion or "").casefold()
    return any(name.strip() and name.strip().casefold() in text for name in board_names)


# --- 내부 ---------------------------------------------------------------------


def _blocks(text: str) -> list[str]:
    """템플릿 본문을 **중괄호를 세어서** 잘라 낸다(안쪽 `{{dts}}`에서 끊기지 않게)."""
    blocks: list[str] = []
    for head in _HEAD.finditer(text):
        depth, i = 0, head.start()
        while i < len(text) - 1:
            pair = text[i : i + 2]
            if pair == "{{":
                depth += 1
                i += 2
                continue
            if pair == "}}":
                depth -= 1
                i += 2
                if depth == 0:
                    blocks.append(text[head.end() : i - 2])
                    break
                continue
            i += 1
    return blocks


def _fields(body: str) -> dict[str, str]:
    """최상위 `|`로만 나눈다 — `{{sortname|A|B}}` 안의 `|`는 칸 구분이 아니다."""
    parts: list[str] = []
    depth, start, i = 0, 0, 0
    while i < len(body):
        pair = body[i : i + 2]
        if pair in ("{{", "[["):
            depth += 1
            i += 2
            continue
        if pair in ("}}", "]]"):
            depth -= 1
            i += 2
            continue
        if body[i] == "|" and depth == 0:
            parts.append(body[start:i])
            start = i + 1
        i += 1
    parts.append(body[start:])
    fields: dict[str, str] = {}
    for part in parts:
        key, sep, value = part.partition("=")
        if sep:
            fields[key.strip().casefold()] = value.strip()
    return fields


def _render(inner: str) -> str:
    """가장 안쪽 템플릿 하나를 글자로 바꾼다. 모르는 템플릿은 지운다(각주 `efn` 등)."""
    name, *params = inner.split("|")
    positional = [p.strip() for p in params if "=" not in p]
    name = name.strip().casefold()
    if name == "sortname":
        return " ".join(positional[:2])
    if name == "sort":
        return positional[-1] if positional else ""
    if name in ("small", "nowrap", "nobr"):
        return positional[0] if positional else ""
    return ""


def _plain(value: str) -> str:
    text = _BR.sub(" ", value)
    while True:
        replaced = _INNER.sub(lambda m: _render(m.group(1)), text)
        if replaced == text:
            break
        text = replaced
    return _SPACE.sub(" ", _TAGS.sub("", text)).strip()


def _int_of(value: str) -> int | None:
    found = _LEADING_INT.match(value or "")
    return int(found.group(1)) if found else None


_DATE_FORMATS = ("%B %d, %Y", "%d %B %Y", "%b %d, %Y", "%d %b %Y")


def _parse_day(text: str) -> date | None:
    text = text.strip()
    for fmt in _DATE_FORMATS:
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    numbers = [p.strip() for p in text.split("|")]
    if len(numbers) >= 3 and all(n.isdigit() for n in numbers[:3]):
        try:
            return date(int(numbers[0]), int(numbers[1]), int(numbers[2]))
        except ValueError:
            return None
    return None


def _template_args(value: str, names: tuple[str, ...]) -> list[str] | None:
    pattern = re.compile(
        r"\{\{\s*(?:" + "|".join(re.escape(n) for n in names) + r")\s*\|([^{}]*)\}\}",
        re.IGNORECASE,
    )
    found = pattern.search(value or "")
    if found is None:
        return None
    return [p.strip() for p in found.group(1).split("|") if "=" not in p]


def _date_of(value: str) -> date | None:
    args = _template_args(value, ("dts",))
    if args is None:
        return _parse_day(_plain(value))
    return (
        _parse_day("|".join(args))
        if len(args) >= 3
        else _parse_day(args[0] if args else "")
    )


def _days_of(value: str) -> tuple[int | None, bool]:
    """(끝난 재위의 일수, 지금 재위인가)."""
    args = _template_args(value, ("age in days", "age in days nts"))
    if args is not None:
        # 날짜 글자(`August 14, 2026`) 또는 숫자 세 칸 묶음(`2026|8|14`) 두 꼴이다.
        if args and all(a.isdigit() for a in args):
            dates = [
                _parse_day("|".join(args[i : i + 3]))
                for i in range(0, len(args) - 2, 3)
            ]
        else:
            dates = [_parse_day(a) for a in args[:2]]
        if len(dates) == 1:
            return None, dates[0] is not None
        if len(dates) < 2 or dates[0] is None or dates[1] is None:
            return None, False
        return (dates[1] - dates[0]).days, False
    plain = _plain(value)
    if plain.isdigit():
        return int(plain), False
    return None, False
