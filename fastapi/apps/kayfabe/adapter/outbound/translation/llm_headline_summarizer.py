"""LLM 기사 요약기 — 헤드라인 번역기와 같은 허브 생성 포트(지금은 Groq)를 쓴다.

**전문 번역이 아니라 요약이다**(사용자 결정 · 2026-12-29). 경기별 결과·승자·특이사항
위주로 몇 줄만 쓰게 하고, 원문 문장을 길게 옮기지 말라고 시킨다.

**선수 이름은 영어 링네임 그대로** 둔다. 제목 번역은 명부 한글 용어집을 쓰지만, 요약은
본문에 나오는 이름이 수십 개라 용어집을 다 실으면 프롬프트가 길어지고(Groq 무료 등급은
분당 8,000토큰), 용어집에 없는 이름을 모델이 제멋대로 음역하면 이름이 섞인다.

호출은 **한 번만** 한다. 번역기는 429 뒤 30초씩 기다려 다시 하지만, 여기는 사람이 팝업을
열고 기다리는 요청 안이다 — 실패하면 502로 돌려주고 다음 클릭에 다시 시도한다.
"""

from __future__ import annotations

import logging

from kayfabe.app.ports.output.headline_summarizer import HeadlineSummarizer
from kayfabe.domain.services.headline_summary_text import normalize_summary
from ontology.app.dtos.gemini_generation_dto import GeminiGenerationCommand
from ontology.app.ports.input.gemini_generation_use_case import GeminiGenerationUseCase

logger = logging.getLogger("uvicorn.error")

#: 모델에 넣는 원문 상한(글자). 약 4,000토큰 — 결과 리포트는 앞에서부터 경기 순서라
#: 잘리면 뒤쪽(메인 이벤트)이 빠질 수 있다. 분당 토큰 한도와 맞바꾼 값이다.
MAX_INPUT_CHARS = 16_000

_PROMPT = """You summarize an English pro-wrestling results report for Korean readers.

Write a SHORT SUMMARY in Korean, not a translation.

Rules:
- 5 to 12 lines. Each line starts with "- " and is one short Korean sentence or phrase.
- Focus on match results: who faced whom, who won, title changes, and notable incidents
  (returns, injuries, attacks, announcements). Follow the order of the show.
- Do NOT copy or translate the article's sentences at length. Do not quote the writer's
  opinions or ratings.
- Keep every person, ring name and team name in its original English spelling.
- Keep show, event, championship and company names in English (Raw, SmackDown, NXT,
  WrestleMania, WWE, AEW, World Tag Team Championship...).
- Use only facts stated in the article. If a result is not stated, do not guess.
- Plain text only: no markdown, no bold, no headings, no numbering. Under 1,000 characters.

Title: {title}

Article:
{text}"""


class LlmHeadlineSummarizer(HeadlineSummarizer):
    def __init__(self, generator: GeminiGenerationUseCase, *, model: str) -> None:
        self._generator = generator
        self._model = model

    @property
    def model_name(self) -> str:
        return self._model

    async def summarize(self, title: str, text: str) -> str | None:
        prompt = _PROMPT.format(title=title, text=text[:MAX_INPUT_CHARS])
        try:
            chunks = [
                chunk
                async for chunk in self._generator.stream_generate(
                    GeminiGenerationCommand(prompt=prompt, model=self._model)
                )
            ]
        except Exception as exc:  # noqa: BLE001 — 요약 실패는 502로 돌려준다
            logger.warning("[LlmHeadlineSummarizer] 호출 실패 | %s", exc)
            return None
        summary = normalize_summary("".join(chunks))
        if summary is None:
            logger.warning("[LlmHeadlineSummarizer] 요약 형식 아님 — 버린다")
        return summary
