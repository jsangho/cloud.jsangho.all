"""선수 위키 첫머리 요약기 — 헤드라인 요약기와 같은 허브 생성 포트(지금은 Groq)를 쓴다.

**링네임은 영어 그대로** 둔다(`llm_headline_summarizer`와 같은 이유 — 모델이 제멋대로
음역하면 이름이 섞인다). 원문에 없는 사실을 보태지 말라고 시킨다.

호출은 한 번만 한다. 실패하면 `None`이고 수집 스크립트는 요약 없이 행을 쓴다 —
다음 실행에서 다시 만든다.
"""

from __future__ import annotations

import logging

from kayfabe.app.ports.output.wrestler_wiki_summarizer import WrestlerWikiSummarizer
from kayfabe.domain.services.wrestler_wiki_summary_text import (
    normalize_profile_summary,
)
from ontology.app.dtos.gemini_generation_dto import GeminiGenerationCommand
from ontology.app.ports.input.gemini_generation_use_case import GeminiGenerationUseCase

logger = logging.getLogger("uvicorn.error")

#: 원문 상한(글자). 첫머리 글은 보통 2~4천 자라 대개 통째로 들어간다.
MAX_INPUT_CHARS = 6_000

_PROMPT = """You summarize the lead section of an English Wikipedia article about a
professional wrestler for Korean readers.

Rules:
- Write 3 to 4 sentences of natural Korean, as one plain paragraph.
- Use only facts stated in the text below. Do not add, infer or update anything.
- Keep every ring name, real name and team/stable name in its original English spelling.
- Keep company, brand, show, event and championship names in English (WWE, Raw,
  SmackDown, NXT, AEW, WrestleMania, World Heavyweight Championship...).
- No markdown, no bullet points, no headings. Under 500 characters.

Wrestler: {name}

Text:
{text}"""


class LlmWrestlerWikiSummarizer(WrestlerWikiSummarizer):
    def __init__(self, generator: GeminiGenerationUseCase, *, model: str) -> None:
        self._generator = generator
        self._model = model

    @property
    def model_name(self) -> str:
        return self._model

    async def summarize(self, wrestler_name: str, lead_text: str) -> str | None:
        prompt = _PROMPT.format(name=wrestler_name, text=lead_text[:MAX_INPUT_CHARS])
        try:
            chunks = [
                chunk
                async for chunk in self._generator.stream_generate(
                    GeminiGenerationCommand(
                        # 짧은 요약이라 생각을 줄인다 — 기본값이면 생각이 출력 한도를
                        # 먹어 요약이 잘린다(gpt-oss-20b 실측).
                        prompt=prompt,
                        model=self._model,
                        reasoning_effort="low",
                    )
                )
            ]
        except Exception as exc:  # noqa: BLE001 — 요약 실패는 요약 없이 넘어간다
            logger.warning("[LlmWrestlerWikiSummarizer] 호출 실패 | %s", exc)
            return None
        summary = normalize_profile_summary("".join(chunks))
        if summary is None:
            logger.warning("[LlmWrestlerWikiSummarizer] 요약 형식 아님 — 버린다")
        return summary
