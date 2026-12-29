"""서사·루머 에이전트 테스트 — 하네스 §10-T5.

**LLM을 부르지 않는다.** 페이크 생성 유스케이스가 정해진 문자열을 흘려보낸다.
여기서 고정하는 계약은 넷이다.

1. 출처 있는 자료가 없으면 **모델을 아예 부르지 않는다** (근거 없는 예측 금지 · 비용)
2. 카드에 없는 pick은 의견 없음으로 낮춘다 (없는 선택지가 득표하면 승률이 틀어진다)
3. 응답이 JSON이 아니면 `AgentUnavailableError` — 조용히 0.5를 만들지 않는다
4. 사용자 문구로 나가는 것은 pick·확신·요약·출처뿐이다 (모델 이름·프롬프트 비노출)

**Phase 4가 4번의 자리를 옮겼다.** 모델 이름과 프롬프트 해시는 이제 리포트에
`AgentRuntime`으로 붙어 DB까지 간다 — 막는 것은 *응답*이지 *기록*이 아니다.
그 경계와 판 식별자의 계약은 `test_agent_runtime_versions.py`가 따로 본다.

실행:

    cd fastapi
    PYTHONUTF8=1 PYTHONPATH=apps uv run pytest apps/kayfabe/tests -q
"""

from __future__ import annotations

import json
from collections.abc import AsyncIterator
from dataclasses import replace
from datetime import UTC, date, datetime

import pytest

from kayfabe.adapter.outbound.agents import gemini_agent_support
from kayfabe.adapter.outbound.agents.gemini_agent_support import (
    MAX_ATTEMPTS,
    MAX_SUMMARY_CHARS,
    BackupGeneration,
    RateGate,
    build_prompt,
)
from kayfabe.adapter.outbound.agents.rumor_scout_agent import GeminiRumorScout
from kayfabe.adapter.outbound.agents.storyline_gemini_agent import (
    _PERSONA as STORYLINE_PERSONA,
)
from kayfabe.adapter.outbound.agents.storyline_gemini_agent import (
    GeminiStorylineAnalyst,
)
from kayfabe.app.dtos.agent_prediction_dto import (
    KnowledgeChunk,
    MatchContext,
    MatchOption,
)
from kayfabe.app.ports.output.agent_errors import AgentUnavailableError
from kayfabe.domain.entities.agent_prediction import AgentKind
from kayfabe.domain.services.pre_event_interest import WikiInterest
from ontology.app.dtos.gemini_generation_dto import GeminiGenerationCommand

_CONTEXT = MatchContext(
    event_slug="summerslam",
    event_label="SummerSlam 2026",
    match_key="ss26-n2-whc",
    title="World Heavyweight Championship",
    match_format="singles",
    options=(
        MatchOption(pick="left", name="Roman Reigns", is_champion=True),
        MatchOption(pick="right", name="Cody Rhodes"),
    ),
    bookmaker_decimal=(1.6, 2.4),
)

_CHUNKS = (
    KnowledgeChunk(
        text="Roman Reigns가 타이틀 방어전을 앞두고 있다.",
        source_url="https://www.wwe.com/shows/summerslam",
        published_at=datetime(2026, 8, 1, tzinfo=UTC),
    ),
    KnowledgeChunk(
        text="Cody Rhodes는 지난달 부상에서 복귀했다.",
        source_url="https://en.wikipedia.org/wiki/Cody_Rhodes",
    ),
)


class FakeGeneration:
    """`GeminiGenerationUseCase` 대역. 무엇을 물었는지 붙잡아 둔다."""

    def __init__(
        self,
        reply: str = "",
        *,
        error: Exception | None = None,
        fail_times: int = 0,
    ) -> None:
        self.reply = reply
        self.error = error
        #: 앞의 N번은 실패시킨다 — 벤더 일시 장애(503) 재현용.
        self.fail_times = fail_times
        self.prompts: list[str] = []
        self.models: list[str | None] = []

    def stream_generate(self, command: GeminiGenerationCommand) -> AsyncIterator[str]:
        self.prompts.append(command.prompt)
        self.models.append(command.model)

        async def _stream() -> AsyncIterator[str]:
            if self.fail_times > 0:
                self.fail_times -= 1
                raise RuntimeError("503 UNAVAILABLE")
            if self.error is not None:
                raise self.error
            # 스트리밍이므로 조각으로 나뉘어 온다 — 이어 붙여야 JSON이 된다.
            for index in range(0, len(self.reply), 7):
                yield self.reply[index : index + 7]

        return _stream()


def _reply(pick: object, confidence: float = 0.8, summary: str = "명분이 있다.") -> str:
    return json.dumps(
        {"pick": pick, "confidence": confidence, "summary": summary},
        ensure_ascii=False,
    )


@pytest.fixture(autouse=True)
def _no_backoff(monkeypatch: pytest.MonkeyPatch) -> None:
    """재시도 간격을 없앤다 — 검증 대상은 대기 시간이 아니라 재시도 여부다."""
    monkeypatch.setattr(gemini_agent_support, "RETRY_BACKOFF_SECONDS", (0.0, 0.0))


#: 테스트는 한도를 기다리지 않는다 — 여기서 검증하는 것은 페이싱이 아니라 판독이다.
def _open_gate() -> RateGate:
    return RateGate(10_000)


def _storyline(generation: FakeGeneration) -> GeminiStorylineAnalyst:
    return GeminiStorylineAnalyst(generation, rate_gate=_open_gate())  # type: ignore[arg-type]


def _rumor(generation: FakeGeneration) -> GeminiRumorScout:
    return GeminiRumorScout(generation, rate_gate=_open_gate())  # type: ignore[arg-type]


@pytest.mark.asyncio
async def test_storyline_reads_pick_and_sources() -> None:
    generation = FakeGeneration(_reply("left"))

    report = await _storyline(generation).analyze(_CONTEXT, _CHUNKS)

    assert report.agent is AgentKind.STORYLINE
    assert report.pick == "left"
    assert report.weight == 0.8
    assert report.summary == "명분이 있다."
    assert report.sources == (
        "https://www.wwe.com/shows/summerslam",
        "https://en.wikipedia.org/wiki/Cody_Rhodes",
    )


@pytest.mark.asyncio
async def test_prompt_carries_options_and_knowledge_but_no_urls() -> None:
    """프롬프트에 URL을 넣으면 모델이 그럴듯한 다른 주소를 지어내 요약에 섞는다."""
    generation = FakeGeneration(_reply("left"))

    await _storyline(generation).analyze(_CONTEXT, _CHUNKS)

    prompt = generation.prompts[0]
    assert "Roman Reigns" in prompt
    assert "Cody Rhodes는 지난달 부상에서 복귀했다." in prompt
    assert "https://" not in prompt


@pytest.mark.asyncio
@pytest.mark.parametrize("agent_factory", [_storyline, _rumor])
async def test_no_knowledge_means_no_model_call(agent_factory) -> None:
    """근거가 없으면 부르지 않는다 — 비용도 들지 않는다."""
    generation = FakeGeneration(_reply("left"))

    report = await agent_factory(generation).analyze(_CONTEXT, ())

    assert generation.prompts == []
    assert report.pick is None
    assert report.weight == 0.0
    assert report.summary


@pytest.mark.asyncio
async def test_chunks_without_source_are_not_used() -> None:
    """출처를 못 붙이는 지식은 근거로 쓰지 않는다(§3-D6)."""
    generation = FakeGeneration(_reply("left"))
    anonymous = (KnowledgeChunk(text="어디서 봤는지 모를 이야기."),)

    report = await _rumor(generation).analyze(_CONTEXT, anonymous)

    assert generation.prompts == []
    assert report.pick is None


@pytest.mark.asyncio
async def test_null_pick_keeps_summary_as_no_opinion() -> None:
    """루머 에이전트의 기본값에 가깝다 — 왜 못 골랐는지도 근거다."""
    generation = FakeGeneration(_reply(None, 0.0, "출전에 영향을 줄 소식이 없다."))

    report = await _rumor(generation).analyze(_CONTEXT, _CHUNKS)

    assert report.pick is None
    assert report.weight == 0.0
    assert report.summary == "출전에 영향을 줄 소식이 없다."
    assert report.sources == ()


@pytest.mark.asyncio
async def test_name_instead_of_code_is_resolved() -> None:
    """모델이 코드 대신 이름을 답하는 일이 잦다. 카드에 있는 이름이면 받아 준다."""
    generation = FakeGeneration(_reply("Cody Rhodes"))

    report = await _storyline(generation).analyze(_CONTEXT, _CHUNKS)

    assert report.pick == "right"


@pytest.mark.asyncio
async def test_pick_outside_card_becomes_no_opinion() -> None:
    """없는 선택지가 득표를 가져가면 승률이 통째로 틀어진다."""
    generation = FakeGeneration(_reply("Seth Rollins"))

    report = await _storyline(generation).analyze(_CONTEXT, _CHUNKS)

    assert report.pick is None
    assert report.weight == 0.0


@pytest.mark.asyncio
async def test_code_fenced_json_is_accepted() -> None:
    generation = FakeGeneration(f"```json\n{_reply('left')}\n```")

    report = await _storyline(generation).analyze(_CONTEXT, _CHUNKS)

    assert report.pick == "left"


@pytest.mark.asyncio
async def test_confidence_is_clamped() -> None:
    generation = FakeGeneration(_reply("left", 7.5))

    report = await _storyline(generation).analyze(_CONTEXT, _CHUNKS)

    assert report.weight == 1.0


@pytest.mark.asyncio
async def test_long_summary_is_trimmed() -> None:
    generation = FakeGeneration(_reply("left", 0.5, "가" * 500))

    report = await _storyline(generation).analyze(_CONTEXT, _CHUNKS)

    assert len(report.summary) == MAX_SUMMARY_CHARS


@pytest.mark.asyncio
async def test_non_json_answer_is_an_error_not_a_guess() -> None:
    """판독 실패와 '우열을 못 가림'은 다른 상태다(§4-11)."""
    generation = FakeGeneration("아무래도 Roman Reigns가 이길 것 같습니다.")

    with pytest.raises(AgentUnavailableError):
        await _storyline(generation).analyze(_CONTEXT, _CHUNKS)


@pytest.mark.asyncio
async def test_broken_json_is_an_error() -> None:
    generation = FakeGeneration('{"pick": "left", "confidence":}')

    with pytest.raises(AgentUnavailableError):
        await _rumor(generation).analyze(_CONTEXT, _CHUNKS)


@pytest.mark.asyncio
async def test_engine_failure_becomes_agent_unavailable() -> None:
    generation = FakeGeneration(error=RuntimeError("quota exceeded"))

    with pytest.raises(AgentUnavailableError) as caught:
        await _storyline(generation).analyze(_CONTEXT, _CHUNKS)

    # 모델 이름·한도 초과 원문이 사용자 문구로 새지 않는다.
    assert "quota" not in str(caught.value)
    assert "gemini" not in str(caught.value).lower()


@pytest.mark.asyncio
async def test_each_agent_carries_its_own_model() -> None:
    """무료 등급 한도가 모델 단위라, 둘이 같은 모델을 쓰면 서로의 몫을 갉아먹는다."""
    storyline_gen = FakeGeneration(_reply("left"))
    rumor_gen = FakeGeneration(_reply(None))

    await GeminiStorylineAnalyst(
        storyline_gen,  # type: ignore[arg-type]
        model="model-heavy",
        rate_gate=_open_gate(),
    ).analyze(_CONTEXT, _CHUNKS)
    await GeminiRumorScout(
        rumor_gen,  # type: ignore[arg-type]
        model="model-light",
        rate_gate=_open_gate(),
    ).analyze(_CONTEXT, _CHUNKS)

    assert storyline_gen.models == ["model-heavy"]
    assert rumor_gen.models == ["model-light"]


@pytest.mark.asyncio
async def test_model_is_optional() -> None:
    """지정하지 않으면 허브의 기본값(GEMINI_MODEL)이 쓰인다."""
    generation = FakeGeneration(_reply("left"))

    await _storyline(generation).analyze(_CONTEXT, _CHUNKS)

    assert generation.models == [None]


@pytest.mark.asyncio
async def test_transient_failure_is_retried() -> None:
    """503은 벤더 혼잡이다 — 한 번 실패했다고 그 경기를 포기하지 않는다."""
    generation = FakeGeneration(_reply("left"), fail_times=1)

    report = await _storyline(generation).analyze(_CONTEXT, _CHUNKS)

    assert report.pick == "left"
    assert len(generation.prompts) == 2


@pytest.mark.asyncio
async def test_last_attempt_switches_to_fallback_model() -> None:
    """같은 모델만 두드리면 혼잡한 동안 계속 실패한다."""
    generation = FakeGeneration(_reply("left"), fail_times=2)

    report = await GeminiStorylineAnalyst(
        generation,  # type: ignore[arg-type]
        model="model-heavy",
        fallback_model="model-spare",
        rate_gate=_open_gate(),
    ).analyze(_CONTEXT, _CHUNKS)

    assert report.pick == "left"
    assert generation.models == ["model-heavy", "model-heavy", "model-spare"]


@pytest.mark.asyncio
async def test_gives_up_after_max_attempts() -> None:
    """계속 죽으면 그 사실을 감추지 않는다 — 임의 값을 만들지 않는다."""
    generation = FakeGeneration(_reply("left"), fail_times=99)

    with pytest.raises(AgentUnavailableError):
        await _storyline(generation).analyze(_CONTEXT, _CHUNKS)

    assert len(generation.prompts) == MAX_ATTEMPTS


@pytest.mark.asyncio
async def test_other_vendor_backup_answers_when_gemini_is_exhausted() -> None:
    """하루 한도가 주·예비 모델 둘 다 바닥난 날(2026-11-11)에도 리포트가 나온다."""
    gemini = FakeGeneration(_reply("left"), fail_times=99)
    groq = FakeGeneration(_reply("right"))

    report = await GeminiStorylineAnalyst(
        gemini,  # type: ignore[arg-type]
        model="model-heavy",
        fallback_model="model-spare",
        backup=BackupGeneration(groq, "vendor-b"),  # type: ignore[arg-type]
        rate_gate=_open_gate(),
    ).analyze(_CONTEXT, _CHUNKS)

    assert report.pick == "right"
    assert len(gemini.prompts) == MAX_ATTEMPTS
    assert groq.models == ["vendor-b"]
    # 기록에는 **실제로 답한** 모델이 남는다.
    assert report.runtime is not None and report.runtime.model == "vendor-b"


@pytest.mark.asyncio
async def test_backup_is_not_called_when_gemini_answers() -> None:
    groq = FakeGeneration(_reply("right"))

    report = await GeminiRumorScout(
        FakeGeneration(_reply("left")),  # type: ignore[arg-type]
        backup=BackupGeneration(groq, "vendor-b"),  # type: ignore[arg-type]
        rate_gate=_open_gate(),
    ).analyze(_CONTEXT, _CHUNKS)

    assert report.pick == "left"
    assert groq.prompts == []


@pytest.mark.asyncio
async def test_backup_failure_is_still_agent_unavailable() -> None:
    """예비까지 죽으면 감추지 않는다 — 임의 값을 만들지 않는다."""
    with pytest.raises(AgentUnavailableError):
        await GeminiStorylineAnalyst(
            FakeGeneration(_reply("left"), fail_times=99),  # type: ignore[arg-type]
            backup=BackupGeneration(  # type: ignore[arg-type]
                FakeGeneration(_reply("left"), fail_times=1), "vendor-b"
            ),
            rate_gate=_open_gate(),
        ).analyze(_CONTEXT, _CHUNKS)


@pytest.mark.asyncio
async def test_a_pick_that_echoes_our_own_label_is_recovered() -> None:
    """모델이 `describe_match`의 라벨을 값으로 되돌려 준 경우 (2026-09-22 운영 실측).

    `wc26-cruiserweight`에서 `pick='코드 2'`가 와서 대조가 실패했고, 제대로 고른
    의견이 통째로 버려졌다. 그 경기는 배당도 없어 폴백도 못 해 예측 0건으로 끝났다.
    """
    generation = FakeGeneration(_reply("코드 left"))

    report = await _storyline(generation).analyze(_CONTEXT, _CHUNKS)

    assert report.pick == "left"


@pytest.mark.asyncio
async def test_a_pick_that_echoes_the_whole_line_is_recovered() -> None:
    """`코드 left = Roman Reigns`처럼 줄 전체를 베낀 경우."""
    generation = FakeGeneration(_reply("코드 left = Roman Reigns"))

    report = await _storyline(generation).analyze(_CONTEXT, _CHUNKS)

    assert report.pick == "left"


@pytest.mark.asyncio
async def test_a_genuinely_unknown_pick_is_still_refused() -> None:
    """**관대해진 것이 아니다.** 라벨을 걷어낸 뒤에도 카드에 없으면 의견 없음이다."""
    generation = FakeGeneration(_reply("코드 nobody"))

    report = await _storyline(generation).analyze(_CONTEXT, _CHUNKS)

    assert report.pick is None


def test_the_prompt_label_and_the_stripper_share_one_string() -> None:
    """한쪽만 바꾸면 되돌리기가 조용히 멈춘다 — 여기서 묶어 둔다."""
    rendered = gemini_agent_support.describe_match(_CONTEXT)

    assert (
        f"- {gemini_agent_support._OPTION_LABEL_PREFIX}left = Roman Reigns" in rendered
    )


# --- 루머 축의 경계 (2026-09-30) -------------------------------------------


@pytest.mark.asyncio
async def test_rumor_prompt_asks_for_both_kinds_of_reported_future() -> None:
    """**서사와 이 축을 가르는 것은 시제다** — 저쪽은 일어난 일, 이쪽은 일어날 일.

    그 시제 아래 두 갈래가 들어온다: 나설 수 있는가(부상 계열)와 어디로 가기로
    했는가(보도된 푸시·타이틀 계획). 둘째가 빠지면 대부분의 경기에서 할 말이
    없어지는데, 그것이 이 축이 오래 침묵한 이유였다.
    """
    generation = FakeGeneration(_reply("left"))

    await _rumor(generation).analyze(_CONTEXT, _CHUNKS)

    prompt = generation.prompts[0]
    for word in ("부상", "계약 만료", "푸시", "타이틀 계획"):
        assert word in prompt


@pytest.mark.asyncio
async def test_rumor_prompt_forbids_inferring_from_what_already_aired() -> None:
    """추론까지 허용하면 이 축이 서사의 복제가 되고, 같은 근거가 두 표를 갖는다."""
    generation = FakeGeneration(_reply("left"))

    await _rumor(generation).analyze(_CONTEXT, _CHUNKS)

    prompt = generation.prompts[0]
    assert "보도했을 때만" in prompt
    assert "서사 분석가의 몫" in prompt


@pytest.mark.asyncio
async def test_rumor_prompt_rejects_a_mere_card_announcement() -> None:
    """**의견 없음보다 나쁜 것은 틀린 근거로 확신하는 것이다.**

    페르소나를 넓힌 직후 첫 생성에서 모델이 "방어전에 나설 예정"을 근거로 챔피언을
    골라 0.9를 실었다(2026-09-30 실측). 미래에 관한 보도이긴 하나 승자에 대해서는
    아무 말도 하지 않는 자료라, 그 확신은 합성의 확신도만 근거 없이 올린다.
    """
    generation = FakeGeneration(_reply("left"))

    await _rumor(generation).analyze(_CONTEXT, _CHUNKS)

    prompt = generation.prompts[0]
    assert "출전한다는 발표는 승자에 대한 사실이" in prompt
    assert "방어에 성공한다는 뜻이 아닙니다" in prompt


# ---------------------------------------------------------------------------
# 위키 관심도 — 서사만 싣고, 루머는 싣지 않는다
# ---------------------------------------------------------------------------

_INTEREST_CONTEXT = replace(
    _CONTEXT,
    event_date=date(2026, 8, 2),
    wiki_interest=(
        WikiInterest(
            name="Roman Reigns",
            recent_views=52_310,
            previous_views=40_100,
            recent_start=date(2026, 7, 26),
            recent_end=date(2026, 8, 1),
        ),
    ),
)


@pytest.mark.asyncio
async def test_storyline_prompt_carries_pre_event_wiki_interest() -> None:
    generation = FakeGeneration(_reply("left"))

    await _storyline(generation).analyze(_INTEREST_CONTEXT, _CHUNKS)

    prompt = generation.prompts[0]
    assert "2026-07-26~2026-08-01" in prompt
    assert "- Roman Reigns: 52,310회 (앞 이레 40,100회 · 1.30배)" in prompt
    # 승패 근거가 아니라는 단서가 함께 간다.
    assert "이것만으로 pick을 정하지 말고" in prompt


@pytest.mark.asyncio
async def test_rumor_prompt_does_not_carry_wiki_interest() -> None:
    """같은 숫자가 두 축에 들어가면 합성에서 한 근거가 두 표를 갖는다."""
    generation = FakeGeneration(_reply(None, 0.0))

    await _rumor(generation).analyze(_INTEREST_CONTEXT, _CHUNKS)

    assert "위키 관심도" not in generation.prompts[0]


@pytest.mark.asyncio
async def test_wiki_interest_alone_does_not_call_the_model() -> None:
    """관심도는 자료가 아니다 — 출처 있는 지식이 없으면 여전히 부르지 않는다."""
    generation = FakeGeneration(_reply("left"))

    report = await _storyline(generation).analyze(_INTEREST_CONTEXT, ())

    assert generation.prompts == []
    assert report.pick is None


@pytest.mark.asyncio
async def test_storyline_prompt_is_unchanged_without_interest() -> None:
    with_flag = FakeGeneration(_reply("left"))
    await _storyline(with_flag).analyze(_CONTEXT, _CHUNKS)
    assert with_flag.prompts[0] == build_prompt(STORYLINE_PERSONA, _CONTEXT, _CHUNKS)
