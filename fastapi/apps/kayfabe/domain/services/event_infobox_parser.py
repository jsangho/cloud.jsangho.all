"""위키 대회 문서 첫머리 정보 상자(`{{Infobox wrestling event}}`)를 읽는 **순수 파서**.

지금은 관중 수(`attendance`) 하나만 읽는다. 실측(SummerSlam 2026)한 꼴은 셋이다.

    |attendance = 48,193<ref>...</ref>
    |attendance = {{plainlist|
    * Night 1: 36,683<ref>...</ref>
    * Night 2: 33,086<ref>...</ref>
    * Combined: 69,769}}

**합계 줄이 있으면 그것을 믿는다.** 없고 여러 밤의 숫자만 있으면 더한다 — 이틀짜리
대회의 총관중은 두 밤의 합이 맞다. 숫자가 하나도 없으면(`TBA` 등) `None`이다.
"""

from __future__ import annotations

import re

#: 필드 시작. 값은 다음 필드(`\n|`)나 정보 상자 끝까지 이어질 수 있다(plainlist).
_ATTENDANCE = re.compile(r"^\|\s*attendance\s*=", re.IGNORECASE | re.MULTILINE)
_NEXT_FIELD = re.compile(r"\n\s*\|\s*[a-z_ ]+\s*=|\n\}\}", re.IGNORECASE)
_REF = re.compile(r"<ref[^>]*/>|<ref[^>]*>.*?</ref>", re.IGNORECASE | re.DOTALL)
_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
#: 천 단위 쉼표가 있는 수, 또는 세 자리 이상의 맨 수. 날짜(`Night 1`)의 `1`은 빼려고
#: 세 자리 이상만 본다 — 관중이 100명 아래인 PLE는 없다.
_NUMBER = re.compile(r"(?<![\d,])(\d{1,3}(?:,\d{3})+|\d{3,})(?![\d,])")
_TOTAL = re.compile(r"\b(?:combined|total)\b[^0-9]*", re.IGNORECASE)


def parse_attendance(lead_text: str) -> int | None:
    """문서 첫머리 위키텍스트 → 관중 수. 모르면 `None`."""
    head = _ATTENDANCE.search(lead_text or "")
    if head is None:
        return None
    rest = lead_text[head.end() :]
    end = _NEXT_FIELD.search(rest)
    value = _COMMENT.sub("", _REF.sub("", rest[: end.start()] if end else rest))

    total = _TOTAL.search(value)
    if total is not None:
        after = _NUMBER.search(value, total.end())
        if after is not None:
            return _to_int(after.group(1))
    numbers = [_to_int(n) for n in _NUMBER.findall(value)]
    return sum(numbers) if numbers else None


def _to_int(text: str) -> int:
    return int(text.replace(",", ""))
