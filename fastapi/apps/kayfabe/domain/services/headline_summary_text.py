"""기사 요약 문장 다듬기 — 모델 출력을 화면 계약(평문 · `- ` 줄 · 1200자)에 맞춘다.

모델은 시켜도 마크다운(`**굵게**`·`# 제목`·`1.` 번호)을 섞는다. 화면은 평문을 줄 단위로
그리므로 여기서 규칙으로 걷어 낸다. 한국어가 한 글자도 없거나 줄이 너무 적으면 요약이
아니라고 보고 `None` 을 돌려준다 — 영어 원문을 그대로 옮긴 출력이 저장되는 것보다
실패로 다시 시도하게 두는 편이 낫다.
"""

import re

#: 화면 계약: 대략 5~12줄 · 1200자 이내.
MAX_LINES = 12
MAX_CHARS = 1200
#: 이보다 적으면 요약으로 보지 않는다.
MIN_LINES = 2

_BULLET = re.compile(r"^\s*(?:[-*•·‣▪–—]+|\d{1,2}[.)])\s*")
_HEADING = re.compile(r"^\s*#{1,6}\s*")
_EMPHASIS = re.compile(r"(\*\*|__|\*|`)")
_HANGUL = re.compile(r"[가-힣]")


def normalize_summary(text: str) -> str | None:
    """모델 출력 → 줄마다 `- ` 로 시작하는 평문. 요약이라 볼 수 없으면 `None`."""
    lines: list[str] = []
    for raw in text.splitlines():
        line = _EMPHASIS.sub("", _HEADING.sub("", raw)).strip()
        line = _BULLET.sub("", line).strip()
        if not line:
            continue
        lines.append(f"- {line}")
        if len(lines) == MAX_LINES:
            break

    kept: list[str] = []
    size = 0
    for line in lines:
        # 줄 하나가 홀로 한도를 넘으면 잘라서라도 싣는다 — 첫 줄이 길다고 빈 요약이 되면 안 된다.
        if not kept and len(line) > MAX_CHARS:
            kept.append(line[: MAX_CHARS - 1] + "…")
            break
        extra = len(line) + (1 if kept else 0)
        if size + extra > MAX_CHARS:
            break
        kept.append(line)
        size += extra

    if len(kept) < MIN_LINES or not _HANGUL.search("".join(kept)):
        return None
    return "\n".join(kept)
