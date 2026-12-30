"use client";

import { useEffect } from "react";
import Link from "next/link";
import { GeminiChatPanel } from "@/components/gemini-chat-panel";
import { BirthdayCard } from "@/components/data-center/birthday-card";
import { AiPredictionCard } from "@/components/home/ai-prediction-card";
import { KayfabeIntro } from "@/components/home/kayfabe-intro";
import { CurrentChampionsCard } from "@/components/home/current-champions-card";
import { KpiStrip } from "@/components/home/kpi-strip";
import { PageviewRisersCard } from "@/components/home/pageview-risers-card";
import { PleAiScoreboard } from "@/components/ple-ai-scoreboard";
import { LeaderboardPreview } from "@/components/leaderboard-preview";
import { NextPleCountdownCard } from "@/components/next-ple-countdown-card";
import { WweArenaShell } from "@/components/wwe-arena-shell";

export default function HomePage() {
  useEffect(() => {
    window.scrollTo({ top: 0, left: 0, behavior: "auto" });
  }, []);

  return (
    <WweArenaShell>
      {/* 인트로는 이 화면에만 선다 — 제품 화면·공유 링크는 막지 않는다 */}
      <KayfabeIntro />
      <div className="flex flex-col">
        {/*
         * ── 상단 (KAYFABE 2.0 §2) — 홈 하단과 같은 지면 문법 (2026-12-28) ──────
         * 영상은 뺐다. 화면 왼쪽 절반을 먹으면서 아무 정보도 주지 않았고, 하단을
         * 「상자 없이 잉크 선」으로 바꾼 뒤에는 혼자 다른 화면처럼 보였다. 그 자리에
         * 실제 숫자(KPI 점수판)가 선다 — 숫자가 주인공이다(DESIGN §1).
         * 밝은 밴드(`arena-band`)도 뺐다 — 하단처럼 캔버스 위에 바로 선다.
         *
         * **다크 면으로 바꿨다** (2026-12-29 사용자 — 「상단 색감을 하단에 맞춰」). 바로 아래
         * 「다음 PLE」 띠와 같은 방법(구역에 `.dark` → 토큰만 바뀐다)이라 두 면이 이어져 한
         * 덩어리 중계 화면으로 읽힌다.
         *
         * **라이트 모드는 따로 둔다** (2026-12-30 사용자 — 「이건 다크 모드 느낌이니 라이트 모드도
         * 따로」). `.dark` 고정을 걷어 테마를 따른다 — 다크에서는 위 모습 그대로다.
         */}
        <div className="border-t border-border bg-card text-foreground dark:bg-card-2">
          <section className="mx-auto w-full max-w-6xl px-4 pt-10 pb-12 sm:pt-14">
            <div className="grid grid-cols-1 gap-12 lg:grid-cols-[minmax(0,7fr)_minmax(0,5fr)] lg:gap-14">
              <div className="min-w-0">
                <p className="font-sport text-sm tracking-[0.3em] text-brand-link">KAYFABE</p>
                <h1 className="mt-3 font-sport text-5xl leading-[0.95] text-foreground sm:text-6xl lg:text-7xl">
                  WWE DATA &amp;
                  <br />
                  PREDICTION
                </h1>
                <p className="mt-4 max-w-lg text-base text-muted-foreground sm:text-lg">
                  경기를 예측하고 데이터를 분석합니다.
                </p>

                <div className="mt-6 flex flex-wrap items-center gap-3">
                  <Link
                    href="/ple"
                    className="inline-flex h-10 items-center rounded-full bg-primary px-5 text-sm font-semibold text-primary-foreground transition-colors hover:bg-brand-hover"
                  >
                    PLE 예측하기
                  </Link>
                  <Link
                    href="/rankings"
                    className="inline-flex h-10 items-center rounded-full border border-border px-5 text-sm font-semibold text-foreground transition-colors hover:bg-card"
                  >
                    랭킹 보기
                  </Link>
                </div>

                {/* KPI — 실제 수치만 (§7·§12). 좁은 칸이라 2×2로 선다. */}
                <section className="mt-10" aria-label="서비스 현황">
                  <KpiStrip className="lg:grid-cols-2" />
                </section>
              </div>

              {/* 오른쪽 기둥 — AI 예측이 주인공이고 생일은 그 아래 곁다리다. */}
              <div className="flex w-full min-w-0 flex-col gap-10">
                <AiPredictionCard />
                <BirthdayCard limit={3} />
              </div>
            </div>
          </section>
        </div>

        {/*
         * ── 메인 이벤트 — 다음 PLE (§4) ───────────────────────────────────
         * 홈 하단의 유일한 「면」이다. 나머지 구역은 상자 없이 굵은 선으로 연다 —
         * 같은 카드 여섯 장이 나란하던 것이 위계를 평평하게 만들었다(2026-12-28).
         */}
        <NextPleCountdownCard />

        {/* ── 현재 챔피언 · 급상승 (§6) — 예측 순위는 아래로 내렸다(2026-12-28) ── */}
        <section className="mx-auto w-full max-w-6xl px-4 py-10">
          <div className="grid grid-cols-1 gap-10 lg:grid-cols-[minmax(0,5fr)_minmax(0,7fr)]">
            <CurrentChampionsCard />
            {/* 데이터가 없으면 스스로 사라진다 — 그때 순위표가 혼자 남는다. */}
            <PageviewRisersCard />
          </div>
        </section>

        {/* ── AI 예측 기록 (§5) — KPI의 AI 칸이 `#ai-record`로 여기를 가리킨다 ── */}
        <div className="pb-10">
          <PleAiScoreboard />
        </div>

        {/* ── 예측 순위 — 참가자가 적어 홈 위쪽에서 내렸다. 데이터가 쌓이면 다시 올린다. ── */}
        <section className="mx-auto w-full max-w-6xl px-4 pb-10">
          <LeaderboardPreview className="lg:max-w-xl" />
        </section>

        {/* 챗은 입력하는 자리라 상자를 남긴다 — 하단에서 면이 있는 것은 이것과 다음 PLE뿐이다.
            대화가 비면 입력창 높이만 차지하고, 쌓이면 max-h까지 자란 뒤 안에서 스크롤한다. */}
        <section className="mx-auto w-full max-w-6xl px-4 pb-12" aria-labelledby="home-chat-title">
          <div className="rounded-2xl border border-border bg-card p-5 sm:p-6">
            <h2 id="home-chat-title" className="text-lg font-bold text-foreground">
              Gemini에게 물어보기
            </h2>
            <GeminiChatPanel className="mt-3 h-auto min-h-0 max-h-[min(60dvh,560px)]" />
          </div>
        </section>
      </div>
    </WweArenaShell>
  );
}
