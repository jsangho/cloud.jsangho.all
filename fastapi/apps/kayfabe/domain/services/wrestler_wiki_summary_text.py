"""선수 위키 요약 문장 다듬기 — 모델 출력을 화면 계약(평문 한 문단 · 600자)에 맞춘다.

기사 요약(`headline_summary_text`)은 `- ` 줄 목록이지만 이쪽은 **3~4문장 한 문단**이다.
모델이 섞는 마크다운(굵게·제목·글머리)을 걷어 내고 줄을 한 문단으로 잇는다. 한국어가
한 글자도 없으면 요약이 아니라고 보고 `None` — 영어 원문을 옮긴 출력을 저장하지 않는다.
"""

from __future__ import annotations

import re

MAX_CHARS = 600

_BULLET = re.compile(r"^\s*(?:[-*•·‣▪–—]+|\d{1,2}[.)])\s*")
_HEADING = re.compile(r"^\s*#{1,6}\s*")
_EMPHASIS = re.compile(r"(\*\*|__|\*|`)")
_SPACES = re.compile(r"\s+")
_HANGUL = re.compile(r"[가-힣]")


def normalize_profile_summary(text: str) -> str | None:
    """모델 출력 → 평문 한 문단. 요약이라 볼 수 없으면 `None`."""
    lines = [
        _BULLET.sub("", _EMPHASIS.sub("", _HEADING.sub("", raw))).strip()
        for raw in (text or "").splitlines()
    ]
    summary = _SPACES.sub(" ", " ".join(ln for ln in lines if ln)).strip()
    if not summary or not _HANGUL.search(summary):
        return None
    if len(summary) > MAX_CHARS:
        # 문장 끝(`.`)에서 자른다. 그런 자리가 없으면 글자 수로 자른다.
        cut = summary.rfind(".", 0, MAX_CHARS)
        summary = summary[: cut + 1] if cut > 0 else summary[: MAX_CHARS - 1] + "…"
    return summary
