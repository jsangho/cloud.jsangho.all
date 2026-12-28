"""뉴스 제목 번역의 용어집과 날짜 표기 — 모델에 맡기지 않는 부분.

- 용어집: 명부의 한글 이름(사람) + `PLACE_NAMES_KO`(경기장·도시) 중 **그 묶음 제목에
  나오는 것만**. 한글 표기가 일반 낱말과 같은 이름은 영어를 괄호로 붙인다 — 「페이지」는
  웹 페이지로, 「미친」은 형용사로 읽힌다(2026-12-28 사용자 지적).
- 날짜: 미국식 `12/25/26`을 `2026년 12월 25일`로. 모델이 날짜를 바꿔 옮긴 일이 있어
  (12/25/26 → 12/26/27) 번역 뒤에 규칙으로 바꾼다.
"""

import re

from kayfabe.domain.services.legend_names import (
    CASE_SENSITIVE_NAMES_KO,
    LEGEND_NAMES_KO,
)
from kayfabe.domain.services.place_names import PLACE_NAMES_KO
from kayfabe.domain.services.riser_reasons import mentions

#: 한글 표기만으로는 이름인지 모르는 선수 — 표기 뒤에 영어 이름을 붙인다.
AMBIGUOUS_KO_NAMES: frozenset[str] = frozenset({"Paige", "Michin"})


def glossary_for(titles: list[str], known: dict[str, str | None]) -> dict[str, str]:
    """제목 묶음에 나오는 이름·지명 → 한글 표기. 명부 이름이 지명보다 우선한다."""
    glossary: dict[str, str] = {}
    for en, ko in {**PLACE_NAMES_KO, **LEGEND_NAMES_KO, **known}.items():
        if not ko or not any(mentions(en, t) for t in titles):
            continue
        glossary[en] = f"{ko}({en})" if en in AMBIGUOUS_KO_NAMES else ko
    for en, (pattern, ko) in CASE_SENSITIVE_NAMES_KO.items():
        if en not in glossary and any(re.search(pattern, t) for t in titles):
            glossary[en] = ko
    return glossary


def enforce_glossary(text: str, glossary: dict[str, str]) -> str:
    """번역에 영어로 남은 용어집 이름을 한글 표기로 바꾼다.

    모델이 용어집을 받고도 약칭·이름을 영어로 둘 때가 있다(2026-12-28 실측: 「MSG서」).
    긴 이름부터 바꾸고(`New York City`가 `New York`보다 먼저), 한글 표기 안에 영어가
    들어 있는 항목(「페이지(Paige)」)은 건너뛴다 — 바꾸면 괄호가 겹친다.
    """
    for en in sorted(glossary, key=len, reverse=True):
        ko = glossary[en]
        if en == ko or en in ko:
            continue
        # 경계는 영문·숫자만 본다 — 한국어 조사(「MSG서」)는 붙어 있어도 경계다.
        # 둥근 따옴표로 쓴 `D’Angelo`도 같은 이름이다.
        for variant in {en, en.replace("'", "\u2019")}:
            text = re.sub(
                rf"(?<![A-Za-z0-9]){re.escape(variant)}(?![A-Za-z0-9])", ko, text
            )
    return text


#: 번역에서 철자 그대로 남아야 하는 단체·쇼 약칭. 2026-12-28 실측: `AEW` → 「AEK」.
PROTECTED_ACRONYMS: tuple[str, ...] = (
    "WWE",
    "AEW",
    "NXT",
    "TNA",
    "ROH",
    "NJPW",
    "AAA",
    "CMLL",
    "TKO",
    "ECW",
    "WCW",
    "PLE",
)

_ACRONYM = re.compile(
    r"(?<![A-Za-z0-9])(" + "|".join(PROTECTED_ACRONYMS) + r")(?![A-Za-z0-9])"
)


def keeps_acronyms(source: str, translated: str) -> bool:
    """원문의 단체·쇼 약칭이 번역에 **같은 횟수 이상** 그대로 있는가."""
    found = _ACRONYM.findall(translated)
    for acronym in _ACRONYM.findall(source):
        if acronym not in found:
            return False
        found.remove(acronym)
    return True


# `월/일/연`은 어디서나, 연도 없는 `월/일`은 괄호로 싸였을 때만 날짜로 본다 —
# 리포트 제목은 `(12/25)`로 쓰고, 괄호 밖의 `10/10`은 점수일 때가 많다.
# `24/7`·`50/50`은 월 범위에서 걸러진다.
_US_DATE = re.compile(
    r"(?<![\d/])(\d{1,2})/(\d{1,2})/(\d{4}|\d{2})(?![\d/])"
    r"|\((\d{1,2})/(\d{1,2})\)"
)


def koreanize_dates(text: str) -> str:
    """`12/25/26` → `2026년 12월 25일`, `(12/25)` → `(12월 25일)`. 날짜가 아니면 그대로."""

    def repl(m: re.Match[str]) -> str:
        if m.group(4) is not None:
            month, day, year = int(m.group(4)), int(m.group(5)), None
        else:
            month, day, year = int(m.group(1)), int(m.group(2)), m.group(3)
        if not (1 <= month <= 12 and 1 <= day <= 31):
            return m.group(0)
        md = f"{month}월 {day}일"
        if year is None:
            return f"({md})"
        return f"{2000 + int(year) if len(year) == 2 else int(year)}년 {md}"

    return _US_DATE.sub(repl, text)
