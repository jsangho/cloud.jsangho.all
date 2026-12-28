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

import json
import logging
import re

from kayfabe.app.ports.output.headline_translator import HeadlineTranslator
from ontology.app.dtos.gemini_generation_dto import GeminiGenerationCommand
from ontology.app.ports.input.gemini_generation_use_case import GeminiGenerationUseCase

logger = logging.getLogger("uvicorn.error")

_PROMPT = """You translate English pro-wrestling news headlines into natural Korean headlines.

Rules:
- Person names listed in the glossary below MUST be written with the given Korean spelling.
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


class LlmHeadlineTranslator(HeadlineTranslator):
    def __init__(
        self, generator: GeminiGenerationUseCase, *, model: str | None = None
    ) -> None:
        self._generator = generator
        self._model = model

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
        try:
            chunks = [
                chunk
                async for chunk in self._generator.stream_generate(
                    GeminiGenerationCommand(prompt=prompt, model=self._model)
                )
            ]
        except Exception as exc:  # noqa: BLE001 — 번역 실패는 원문으로 버틴다
            logger.warning("[LlmHeadlineTranslator] 호출 실패 | %s", exc)
            return [None] * len(titles)
        return parse_translations("".join(chunks), expected=len(titles))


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
