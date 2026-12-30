from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class GeminiGenerationCommand:
    prompt: str
    #: 쓸 모델. 비우면 어댑터의 기본값(`GEMINI_MODEL` 환경변수)을 쓴다.
    #:
    #: 무료 등급의 호출 한도가 **모델 단위**라, 부르는 쪽이 모델을 나눠 쓰면 서로의
    #: 한도를 갉아먹지 않는다. 그래서 호출마다 지정할 수 있게 열어 둔다.
    model: str | None = None
    #: 추론 모델이 답 전에 생각에 쓰는 양(`low`·`medium`·`high`). 비우면 보내지 않는다 —
    #: 지원하는 어댑터(Groq gpt-oss)만 쓰고 나머지는 무시한다. 2026-12-30: gpt-oss-20b 가
    #: 기본값으로 생각에 1.8천 토큰을 써 짧은 요약이 출력 한도에서 잘렸다.
    reasoning_effort: str | None = None
