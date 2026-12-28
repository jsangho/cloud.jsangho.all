"""LLM 헤드라인 번역기 — 허브의 생성 포트(지금은 Groq)를 쓴다.

**Gemini를 쓰지 않는 이유**: 무료 등급이 모델당 하루 20요청이고 예측·결과 확정이 이미
그 통을 나눠 쓴다. 번역은 여섯 시간마다 돌아 그 한도를 갉아먹으면 안 된다. Groq는
한도가 회사 단위로 따로 잡힌다(`ontology.dependencies.groq_generation_provider`).

**사람 이름은 용어집을 따른다** — 명부의 한글 표기(선수 `wrestlers.korean_name`,
비선수 `wwe_staff.korean_ring_name`) 중 그 묶음의 제목에 나오는 것만 넣는다. 용어집에
없는 이름은 영어 그대로 둔다(모델이 제멋대로 음역하지 않게).

한 번에 여러 제목을 JSON 배열로 보내고 같은 길이의 배열을 받는다. 길이가 다르거나
JSON이 아니면 **그 묶음 전부를 `None`**으로 돌린다 — 엇갈린 번역(남의 제목에 붙은
번역)을 내보내는 것보다 원문이 낫다.
"""

from __future__ import annotations

import asyncio
import json
import logging
import re
from collections.abc import Awaitable, Callable

from kayfabe.app.ports.output.headline_translator import HeadlineTranslator
from kayfabe.domain.services.headline_glossary import (
    enforce_glossary,
    keeps_acronyms,
    koreanize_dates,
)
from ontology.app.dtos.gemini_generation_dto import GeminiGenerationCommand
from ontology.app.ports.input.gemini_generation_use_case import GeminiGenerationUseCase

logger = logging.getLogger("uvicorn.error")

_PROMPT = """You translate English pro-wrestling news headlines into natural Korean headlines.

Rules:
- Names listed in the glossary below (people, venues, cities) MUST be written with the given
  Korean spelling.
- Any other person name, ring name or team name stays in its original English spelling.
- Show names (Raw, SmackDown, NXT), event names (WrestleMania, Royal Rumble...) and company
  names (WWE, AEW, TKO) stay in English.
- Translate everything else into concise Korean headline style. Do not add or drop facts.
- Return ONLY a JSON array of strings, the same length and order as the input. No commentary.

Glossary (English -> Korean):
{glossary}

Input:
{payload}"""

_JSON_ARRAY = re.compile(r"\[.*\]", re.S)
_ATTEMPTS = 3
#: 분당 토큰 한도가 풀리는 데 충분한 시간.
_RETRY_SECONDS = 30.0


class LlmHeadlineTranslator(HeadlineTranslator):
    def __init__(
        self,
        generator: GeminiGenerationUseCase,
        *,
        model: str | None = None,
        sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
    ) -> None:
        self._generator = generator
        self._model = model
        self._sleep = sleep

    async def translate(
        self, titles: list[str], *, glossary: dict[str, str] | None = None
    ) -> list[str | None]:
        if not titles:
            return []
        lines = "\n".join(
            f"{en} -> {ko}" for en, ko in sorted((glossary or {}).items())
        )
        prompt = _PROMPT.format(
            glossary=lines or "(none)",
            payload=json.dumps(titles, ensure_ascii=False),
        )
        for attempt in range(_ATTEMPTS):
            try:
                chunks = [
                    chunk
                    async for chunk in self._generator.stream_generate(
                        GeminiGenerationCommand(prompt=prompt, model=self._model)
                    )
                ]
                break
            except Exception as exc:  # noqa: BLE001 — 번역 실패는 원문으로 버틴다
                # Groq 무료 등급은 분당 8,000토큰이다(2026-12-28 실측 · 429). 한도는
                # 1분 안에 풀리므로 기다렸다 다시 — 그래도 안 되면 원문으로 둔다.
                logger.warning(
                    "[LlmHeadlineTranslator] 호출 실패 %d/%d | %s",
                    attempt + 1,
                    _ATTEMPTS,
                    exc,
                )
                if attempt + 1 == _ATTEMPTS:
                    return [None] * len(titles)
                await self._sleep(_RETRY_SECONDS)
        parsed = parse_translations("".join(chunks), expected=len(titles))
        return [
            koreanize_dates(enforce_glossary(ko, glossary or {}))
            if ko is not None and keeps_numbers(src, ko) and keeps_acronyms(src, ko)
            else None
            for src, ko in zip(titles, parsed, strict=True)
        ]


def parse_translations(text: str, *, expected: int) -> list[str | None]:
    match = _JSON_ARRAY.search(text)
    if not match:
        return [None] * expected
    try:
        values = json.loads(match.group(0))
    except ValueError:
        return [None] * expected
    if not isinstance(values, list) or len(values) != expected:
        return [None] * expected
    return [v.strip() if isinstance(v, str) and v.strip() else None for v in values]


_NUMBER = re.compile(r"\d+")


def keeps_numbers(source: str, translated: str) -> bool:
    """원문의 숫자(날짜·회차·횟수)가 번역에 **그대로 다** 있는가.

    2026-12-28 실측: `SmackDown Results 12/25/26`이 `결과 12/26/27`로 옮겨졌다 — 날짜가
    바뀐 번역은 틀린 사실이다. 숫자가 하나라도 사라지거나 바뀌면 그 번역은 버리고
    원문을 보여 준다(번역이 없는 쪽이 틀린 쪽보다 낫다).
    """
    # 날짜는 양쪽을 같은 한국식으로 펴서 비교한다 — 모델이 `2026년 12월 25일`로 옮겨도
    # 맞는 번역이고, `12/26/27`로 바꾸면 여전히 틀린 번역이다.
    remaining = _NUMBER.findall(koreanize_dates(translated))
    for number in _NUMBER.findall(koreanize_dates(source)):
        if number not in remaining:
            return False
        remaining.remove(number)
    return True
