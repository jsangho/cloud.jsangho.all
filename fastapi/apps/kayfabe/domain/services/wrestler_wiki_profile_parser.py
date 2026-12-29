"""선수 위키 문서 **첫 절(0번)** 에서 프로필을 읽는 **순수 파서**.

입력은 `reduce_markup`을 거친 0번 절 본문이다 — 각주·주석·링크 대괄호·굵게 따옴표는
이미 풀려 있고 템플릿은 남아 있다(`ontology.app.ports.output.wiki_article_port`).

## 정보 상자

`{{Infobox professional wrestler ...}}`를 찾는다. 단독으로 쓰이기도 하고, 다른 상자의
모듈로 끼어 있기도 하다(실측 2026-12-29):

    {{Infobox professional wrestler |name = Iyo Sky ...}}           단독
    {{Infobox person ... | module = {{Infobox professional wrestler|child=yes ...}}}}
                                                                    Roman Reigns

읽는 칸은 셋이다 — `ring_names` · `debut` · `retired`.

- **링네임**은 `<br />`로 잇거나 `{{plainlist|*...}}` · `{{ubl|...}}`로 늘어놓는다.
  `{{nihongo|Io Shirai|紫雷イオ|...}}`처럼 **뜻이 정해진** 템플릿만 풀고, 모르는
  템플릿이나 마크업이 한 항목에라도 남으면 **칸 전체를 비운다** — 반쯤 맞는 목록을
  내지 않는다.
- **데뷔·은퇴**는 `2007` · `March 2007` · `March 4, 2007` · `4 March 2007` 꼴만 받는다.
  주석 템플릿(`{{efn|...}}`)은 각주라 지운다. 그 밖의 꼴(`c. 2005`, `2007 (Mexico)`)은
  비운다 — 읽은 대로 옮기되, 읽지 못한 것을 짐작하지 않는다.

## 첫머리 글

정보 상자·틀·표를 걷어 낸 뒤 남는 **문단**만 잇는다. 이 글은 출처 표시와 요약의
원문으로 저장한다. 템플릿은 뜻이 정해진 몇 개(`nihongo` · `As of` · `'` 등)만 글자로
바꾸고 나머지는 지운다 — 지우면 정보가 줄 뿐이지만, 바꾸는 규칙을 지어내면 없는 말이
생긴다.
"""

from __future__ import annotations

import hashlib
import html
import re
from collections.abc import Callable
from dataclasses import dataclass
from urllib.parse import quote

#: `Infobox wrestler`는 같은 틀의 다른 이름이다(Oba Femi). `...wrestling team`은 팀 상자라
#: 잡지 않는다(`wrestler\b`).
_INFOBOX_HEAD = re.compile(r"\{\{\s*Infobox[ _](?:professional[ _])?wrestler\b", re.I)
_INNERMOST = re.compile(r"\{\{([^{}]*)\}\}")
_BR = re.compile(r"<br\s*/?\s*>", re.IGNORECASE)
_TAG = re.compile(r"</?[a-zA-Z][^>]*>")
_TABLE = re.compile(r"^\{\|.*?^\|\}", re.DOTALL | re.MULTILINE)
_MAGIC_WORD = re.compile(r"__[A-Z]+__")
_SPACES = re.compile(r"[ \t\u00a0]+")
_EMPTY_PARENS = re.compile(r"\(\s*[,;]?\s*\)")
_PAREN_LEADING_PUNCT = re.compile(r"\(\s*[,;]\s*")
_SPACE_BEFORE_PUNCT = re.compile(r"\s+([,.;:)])")
_MARKUP_LEFT = re.compile(r"[{}\[\]<>|=]")

_MONTHS = (
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
)
_MONTH = "(?:" + "|".join(_MONTHS) + ")"
#: 데뷔·은퇴 칸으로 받는 꼴. 이 밖의 꼴은 비운다.
_DATE_VALUE = re.compile(
    rf"^(?:\d{{4}}|{_MONTH} \d{{4}}|{_MONTH} \d{{1,2}}, \d{{4}}|\d{{1,2}} {_MONTH} \d{{4}})$"
)

#: 각주·편집자 표시 — 본문이 아니라 지운다.
_FOOTNOTES = frozenset(
    {
        "efn",
        "efn-ua",
        "efn-lr",
        "refn",
        "sfn",
        "sfnp",
        "notetag",
        "cn",
        "citation needed",
        "fact",
        "better source needed",
        "when",
        "update after",
        "clarify",
    }
)
#: 링네임 목록을 늘어놓는 틀.
_BULLET_LISTS = frozenset({"plainlist", "plain list", "flatlist", "flat list"})
_PIPE_LISTS = frozenset(
    {"ubl", "ublist", "unbulleted list", "hlist", "plainlist/ubl", "unbulleted"}
)

WIKI_BASE_URL = "https://en.wikipedia.org/wiki/"


@dataclass(frozen=True)
class InfoboxFacts:
    #: 읽지 못하면 빈 튜플 — 일부만 맞는 목록은 내지 않는다.
    ring_names: tuple[str, ...] = ()
    debut: str | None = None
    retired: str | None = None


# ---------------------------------------------------------------- 공개 함수


def parse_wrestler_infobox(section_text: str) -> InfoboxFacts | None:
    """0번 절 → 정보 상자의 세 칸. 선수 정보 상자가 없으면 `None`."""
    body = _infobox_body(section_text or "")
    if body is None:
        return None
    params = _named_params(body)
    return InfoboxFacts(
        ring_names=_ring_names(params.get("ring_names") or params.get("names") or ""),
        debut=_date_value(params.get("debut", "")),
        retired=_date_value(params.get("retired", "")),
    )


def lead_plain_text(section_text: str) -> str:
    """0번 절 → 첫머리 문단만 평문으로. 없으면 빈 문자열."""
    text = _render_templates(section_text or "", strict=False) or ""
    text = _TABLE.sub("", text)
    text = _MAGIC_WORD.sub("", text)
    text = _BR.sub(" ", text)
    text = _TAG.sub("", text)
    text = html.unescape(text)

    paragraphs: list[str] = []
    for block in re.split(r"\n\s*\n", text):
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if not lines or not _is_prose(lines):
            continue
        para = " ".join(lines)
        para = _EMPTY_PARENS.sub("", para)
        para = _PAREN_LEADING_PUNCT.sub("(", para)
        para = _SPACES.sub(" ", para)
        para = _SPACE_BEFORE_PUNCT.sub(r"\1", para).strip()
        if para:
            paragraphs.append(para)
    return "\n\n".join(paragraphs)


def lead_hash(lead_text: str) -> str:
    """요약을 다시 만들지 정하는 지문(sha256 hex)."""
    return hashlib.sha256(lead_text.encode("utf-8")).hexdigest()


def article_url(title: str) -> str:
    """정규 제목 → 영어 위키백과 주소."""
    return WIKI_BASE_URL + quote(title.replace(" ", "_"), safe="_()'!,.:-")


# ---------------------------------------------------------------- 정보 상자


def _infobox_body(text: str) -> str | None:
    head = _INFOBOX_HEAD.search(text)
    if head is None:
        return None
    end = _matching_close(text, head.start())
    if end is None:
        return None
    # `{{Infobox professional wrestler` 뒤부터 닫는 `}}` 앞까지.
    return text[head.end() : end]


def _matching_close(text: str, start: int) -> int | None:
    """`start`의 `{{`와 짝이 되는 `}}`의 시작 위치. 짝이 없으면 `None`."""
    depth = 0
    i = start
    while i < len(text) - 1:
        pair = text[i : i + 2]
        if pair == "{{":
            depth += 1
            i += 2
            continue
        if pair == "}}":
            depth -= 1
            if depth == 0:
                return i
            i += 2
            continue
        i += 1
    return None


def _split_top_level(body: str) -> list[str]:
    """`|`로 나누되 안쪽 `{{ }}` · `[[ ]]` 안의 `|`는 건너뛴다."""
    parts: list[str] = []
    depth = 0
    current: list[str] = []
    i = 0
    while i < len(body):
        pair = body[i : i + 2]
        if pair in ("{{", "[["):
            depth += 1
            current.append(pair)
            i += 2
            continue
        if pair in ("}}", "]]") and depth > 0:
            depth -= 1
            current.append(pair)
            i += 2
            continue
        if body[i] == "|" and depth == 0:
            parts.append("".join(current))
            current = []
            i += 1
            continue
        current.append(body[i])
        i += 1
    parts.append("".join(current))
    return parts


def _named_params(body: str) -> dict[str, str]:
    params: dict[str, str] = {}
    for part in _split_top_level(body):
        key, sep, value = part.partition("=")
        if not sep:
            continue
        params[key.strip().lower().replace(" ", "_")] = value.strip()
    return params


def _ring_names(value: str) -> tuple[str, ...]:
    if not value.strip():
        return ()
    items = _list_items(value.strip())
    names: list[str] = []
    for raw in items:
        rendered = _render_templates(raw, strict=True)
        if rendered is None:
            return ()
        name = _SPACES.sub(" ", html.unescape(rendered)).strip().lstrip("*").strip()
        if not name:
            continue
        if _MARKUP_LEFT.search(name):
            return ()
        if name not in names:
            names.append(name)
    return tuple(names)


def _list_items(value: str) -> list[str]:
    """링네임 칸 → 항목 문자열들(아직 템플릿은 그대로)."""
    whole = _whole_template(value)
    if whole is not None:
        name, args = whole
        if name in _BULLET_LISTS and len(args) == 1:
            return [ln for ln in args[0].splitlines() if ln.strip()]
        if name in _PIPE_LISTS:
            # `{{ubl|A<br>B<br>C}}`처럼 인자 하나 안에 `<br>`로 다시 잇기도 한다(Lizzy Rain).
            return [
                item
                for arg in args
                if "=" not in arg.split("{{")[0]
                for item in _split_lines(arg)
            ]
    # 맨 글: `<br />`·줄바꿈으로 잇는다. 줄머리 `*`도 받는다.
    return _split_lines(value)


def _split_lines(value: str) -> list[str]:
    return [p for p in re.split(r"<br\s*/?\s*>|\n", value, flags=re.I) if p.strip()]


def _whole_template(value: str) -> tuple[str, list[str]] | None:
    """값 전체가 템플릿 하나면 (이름, 인자들)."""
    if not value.startswith("{{") or _matching_close(value, 0) != len(value) - 2:
        return None
    parts = _split_top_level(value[2:-2])
    return parts[0].strip().lower(), parts[1:]


def _date_value(value: str) -> str | None:
    rendered = _render_templates(value, strict=True)
    if rendered is None:
        return None
    text = _SPACES.sub(" ", _TAG.sub("", _BR.sub(" ", rendered))).strip()
    return text if _DATE_VALUE.match(text) else None


# ---------------------------------------------------------------- 템플릿


def _render_templates(text: str, *, strict: bool) -> str | None:
    """안쪽 템플릿부터 글자로 바꾼다.

    `strict`면 뜻을 모르는 템플릿을 만난 순간 `None` — 칸을 비우라는 뜻이다.
    아니면 모르는 템플릿은 지운다.
    """
    unknown = False

    def replace(match: re.Match[str]) -> str:
        nonlocal unknown
        rendered = _render_one(match.group(1))
        if rendered is None:
            unknown = True
            return ""
        return rendered

    previous = None
    while previous != text:
        previous = text
        text = _INNERMOST.sub(replace, text)
        if strict and unknown:
            return None
    return text


def _render_one(inner: str) -> str | None:
    """템플릿 하나(`{{`·`}}` 안쪽) → 글자. 뜻을 모르면 `None`."""
    parts = inner.split("|")
    name = parts[0].strip().lower().replace("_", " ")
    positional = [p.strip() for p in parts[1:] if "=" not in p]
    named = {
        k.strip().lower(): v.strip()
        for k, _, v in (p.partition("=") for p in parts[1:] if "=" in p)
    }
    if name in _FOOTNOTES:
        return ""
    handler = _HANDLERS.get(name)
    return handler(positional, named) if handler else None


def _first(positional: list[str], _named: dict[str, str]) -> str | None:
    return positional[0] if positional else None


def _last(positional: list[str], _named: dict[str, str]) -> str | None:
    return positional[-1] if positional else None


def _nihongo(positional: list[str], _named: dict[str, str]) -> str | None:
    """`{{nihongo|영어|일본어|로마자|덧붙임}}` → `영어 (덧붙임)`."""
    if not positional or not positional[0]:
        return None
    extra = positional[3] if len(positional) > 3 and positional[3] else ""
    return f"{positional[0]} ({extra})" if extra else positional[0]


def _as_of(positional: list[str], named: dict[str, str]) -> str | None:
    when = _date_from_parts(positional) if positional else None
    if when is None:
        return None
    if named.get("since", "").lower() in ("y", "yes"):
        return f"since {when}"
    lead = "as of" if named.get("lc", "").lower() in ("y", "yes") else "As of"
    return f"{lead} {when}"


def _date_template(positional: list[str], _named: dict[str, str]) -> str | None:
    return _date_from_parts(positional)


def _date_from_parts(parts: list[str]) -> str | None:
    """`2025|1|5` → `January 5, 2025`. 숫자가 아니면 글자 하나만 받는다."""
    if all(p.isdigit() for p in parts) and 1 <= len(parts) <= 3:
        year = parts[0]
        if len(year) != 4:
            return None
        if len(parts) == 1:
            return year
        month = int(parts[1])
        if not 1 <= month <= 12:
            return None
        if len(parts) == 2:
            return f"{_MONTHS[month - 1]} {year}"
        return f"{_MONTHS[month - 1]} {int(parts[2])}, {year}"
    return parts[0] if len(parts) == 1 and parts[0] else None


def _const(value: str) -> Callable[[list[str], dict[str, str]], str]:
    return lambda _p, _n: value


_HANDLERS: dict[str, Callable[[list[str], dict[str, str]], str | None]] = {
    "nihongo": _nihongo,
    "nihongo2": _first,
    "lang": _last,
    "transl": _last,
    "nowrap": _first,
    "small": _first,
    "abbr": _first,
    "as of": _as_of,
    "birth date": _date_template,
    "birth date and age": _date_template,
    "start date": _date_template,
    "start date and age": _date_template,
    "dts": _date_template,
    "'": _const("'"),
    "hash": _const("#"),
    "snd": _const(" – "),
    "spaced ndash": _const(" – "),
    "ndash": _const("–"),
    "mdash": _const("—"),
    "nbsp": _const(" "),
    "!": _const("|"),
}


# ---------------------------------------------------------------- 첫머리 글


def _is_prose(lines: list[str]) -> bool:
    """정보 상자 잔해·그림 설명(`thumb|...`)·목록·제목이 아닌 문단인가."""
    for line in lines:
        if line[0] in "|!{}*#:;=[":
            return False
        if "|" in line:
            return False
    return True
