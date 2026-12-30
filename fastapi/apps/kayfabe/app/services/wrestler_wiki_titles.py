"""선수 이름 → 그 선수의 위키 문서(정규 제목).

**`이름 (wrestler)`를 먼저 본다.** 위키는 같은 이름의 다른 문서가 있을 때 정확히 이
접미사를 붙인다 — 그래서 이것이 있으면 그것이 그 선수다. 없을 때만 이름 그대로를
쓴다. 거꾸로 하면 `Kyoki`·`Penta` 같은 이름이 동명의 다른 문서로 간다.

동음이의 문서·없는 문서는 **고르지 않는다.** 두 선수가 같은 문서로 가면 둘 다 뺀다 —
어느 쪽의 조회수인지 알 수 없다. 빠진 이름은 보고되고, 사람이 정한다.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass

from ontology.app.ports.output.wiki_title_port import WikiTitlePort

_SUFFIX = " (wrestler)"

#: 규칙이 엉뚱한 문서를 집는 이름 → 그 선수의 문서. Java `TitleChooser.PINNED` 와 같은 표다.
#: `이름 (wrestler)` 가 없고 이름 그대로의 문서가 **동음이의가 아닌 다른 주제**면 규칙이 못
#: 거른다 — `Angel` 은 종교의 천사 문서라 2026-12-28 까지 천사 조회수를 셌다. 고정된 이름은
#: 이 문서만 보고, 없으면 고르지 않는다(규칙으로 되돌아가지 않는다).
#:
#: `Montez Ford`·`Angelo Dawkins` 는 개인 문서가 있는데 `이름 (wrestler)` 가 팀 문서
#: (Street Profits)로 넘어가 두 사람이 같은 문서에 부딪혀 둘 다 빠졌다(2026-12-30).
#: `NARAKU` 는 위키 문서 이름이 `Evil (wrestler)` 다(같은 날 확인).
_PINNED: dict[str, str] = {
    "Angel": "Angel Garza",
    "Montez Ford": "Montez Ford",
    "Angelo Dawkins": "Angelo Dawkins",
    "NARAKU": "Evil (wrestler)",
}


@dataclass(frozen=True)
class TitleChoice:
    #: 선수 이름 → 정규 문서 제목.
    chosen: dict[str, str]
    #: 고르지 못한 선수 이름과 이유.
    skipped: dict[str, str]


async def choose_titles(
    names: Sequence[str], titles: WikiTitlePort
) -> TitleChoice | None:
    """해석 요청이 실패하면 `None` — 절반만 고른 표로 수집을 이어가지 않는다."""
    wanted = [n.strip() for n in names if n and n.strip()]
    resolved = await titles.resolve(
        [
            *(n + _SUFFIX for n in wanted if n not in _PINNED),
            *(_PINNED.get(n, n) for n in wanted),
        ]
    )
    if resolved is None:
        return None

    picked: dict[str, str] = {}
    skipped: dict[str, str] = {}
    for name in wanted:
        if name in _PINNED:
            pinned = resolved.get(_PINNED[name])
            if pinned is not None and pinned.is_usable:
                picked[name] = pinned.canonical or ""
            else:
                skipped[name] = f"고정 문서 없음({_PINNED[name]})"
            continue
        suffixed = resolved.get(name + _SUFFIX)
        plain = resolved.get(name)
        if suffixed is not None and suffixed.is_usable:
            picked[name] = suffixed.canonical or ""
        elif plain is not None and plain.is_usable:
            picked[name] = plain.canonical or ""
        elif plain is not None and plain.is_disambiguation:
            skipped[name] = "동음이의 문서"
        else:
            skipped[name] = "문서 없음"

    shared = {title for title, count in Counter(picked.values()).items() if count > 1}
    for name in [n for n, t in picked.items() if t in shared]:
        skipped[name] = f"다른 선수와 같은 문서({picked.pop(name)})"
    return TitleChoice(chosen=picked, skipped=skipped)
